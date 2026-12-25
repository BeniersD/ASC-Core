#!/usr/bin/env python3
"""
ASC-Core pipeline orchestrator.

Roept de bestaande engine.py aan (spec_refiner -> engineer -> verifier
-> reviewer) en daarna chaos_qa. Elke stap is een harde gate: bij falen
stopt de pipeline, wordt een issue aangemaakt voor de Owner, en faalt de
workflow.

Dit lost het kernprobleem op dat agents "niet draaiden": de workflow had
continue-on-error: true, waardoor een falende engine.py stil werd
weggeschreven. Hier is falen zichtbaar en wordt het geëscaleerd.

Respecteert:
- Grondwet regel 6 (geen continue-on-error in gates)
- AUTONOMY_BOUNDARIES.md (geen omzeilen van gates)
- FREE_TIER_POLICY.md (ASC_FREE_TIER_ONLY doorgegeven aan kinderen)
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = REPO_ROOT / "factory" / "state"
RUN_LOG = STATE_DIR / "pipeline_runs.jsonl"


@dataclass
class Stage:
    name: str
    script: str
    is_gate: bool
    timeout_s: int = 600


def _chaos_qa_script() -> Optional[str]:
    """Zoekt chaos_qa; prefereert roles/, valt terug op root."""
    for candidate in ("factory/roles/chaos_qa.py", "factory/chaos_qa.py"):
        if (REPO_ROOT / candidate).exists():
            return candidate
    return None


def _stages() -> list[Stage]:
    stages = [
        Stage("engine", "factory/engine.py", is_gate=True, timeout_s=900),
    ]
    chaos = _chaos_qa_script()
    if chaos:
        stages.append(Stage("chaos_qa", chaos, is_gate=True, timeout_s=600))
    return stages


@dataclass
class StageResult:
    name: str
    script: str
    is_gate: bool
    returncode: int
    duration_s: float
    stdout: str
    stderr: str
    started_at: str
    finished_at: str

    @property
    def success(self) -> bool:
        return self.returncode == 0


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _log(event: dict) -> None:
    RUN_LOG.parent.mkdir(parents=True, exist_ok=True)
    with RUN_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, sort_keys=True) + "\n")


def _run_stage(stage: Stage, spec_path: str) -> StageResult:
    started = _now()
    t0 = time.time()
    env = os.environ.copy()
    env["ASC_FREE_TIER_ONLY"] = env.get("ASC_FREE_TIER_ONLY", "1")
    env["ASC_SPEC_PATH"] = spec_path
    # Zorg dat `from factory...` werkt ongeacht cwd.
    env["PYTHONPATH"] = str(REPO_ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    try:
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / stage.script), spec_path],
            capture_output=True,
            text=True,
            timeout=stage.timeout_s,
            cwd=str(REPO_ROOT),
            env=env,
        )
        rc = proc.returncode
        stdout = proc.stdout[-4000:]
        stderr = proc.stderr[-4000:]
    except subprocess.TimeoutExpired as exc:
        rc = 124
        stdout = (exc.stdout or "")[-4000:] if isinstance(exc.stdout, str) else ""
        stderr = f"TIMEOUT na {stage.timeout_s}s"
    except Exception as exc:
        rc = 1
        stdout = ""
        stderr = f"EXCEPTION: {exc}"
    duration = round(time.time() - t0, 3)
    return StageResult(
        name=stage.name,
        script=stage.script,
        is_gate=stage.is_gate,
        returncode=rc,
        duration_s=duration,
        stdout=stdout,
        stderr=stderr,
        started_at=started,
        finished_at=_now(),
    )


def _escalate(spec_path: str, stage: Stage, result: StageResult) -> None:
    """Maakt een issue aan voor de Owner bij een falende gate."""
    title = f"[gate-failed] {stage.name} faalt op {Path(spec_path).name}"
    body = (
        f"## Gate failure\n\n"
        f"**Stage:** `{stage.name}`  \n"
        f"**Script:** `{stage.script}`  \n"
        f"**Spec:** `{spec_path}`  \n"
        f"**Exit code:** `{result.returncode}`  \n"
        f"**Duur:** `{result.duration_s}s`\n\n"
        f"### stdout (laatste 4000 tekens)\n```\n{result.stdout}\n```\n\n"
        f"### stderr (laatste 4000 tekens)\n```\n{result.stderr}\n```\n\n"
        f"### Actie vereist\n\n"
        f"Een gate faalde. De pipeline is gestopt. De organisatie heeft geen\n"
        f"toestemming om deze gate te omzeilen (AUTONOMY_BOUNDARIES.md regel 12,\n"
        f"grondwet regel 6). Handmatige interventie of nieuwe spec-versie nodig.\n"
    )
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        print("[escalate] Geen GH_TOKEN/GITHUB_REPOSITORY — issue niet aangemaakt.", file=sys.stderr)
        return
    try:
        proc = subprocess.run(
            [
                "gh", "issue", "create",
                "--title", title,
                "--body", body,
                "--label", "gate-failed,owner-ratification",
            ],
            capture_output=True, text=True, timeout=30,
            cwd=str(REPO_ROOT),
            env={**os.environ, "GH_TOKEN": token},
        )
        if proc.returncode == 0:
            print(f"[escalate] Issue aangemaakt: {proc.stdout.strip()}")
        else:
            print(f"[escalate] Issue aanmaken faalde: {proc.stderr}", file=sys.stderr)
    except Exception as exc:
        print(f"[escalate] Exception: {exc}", file=sys.stderr)


def run_pipeline(spec_path: str) -> int:
    print(f"[pipeline] Start voor spec: {spec_path}")
    spec = Path(spec_path)
    if not spec.exists():
        print(f"[pipeline] ✗ Spec niet gevonden: {spec_path}", file=sys.stderr)
        return 2

    stages = _stages()
    if not stages:
        print("[pipeline] ✗ Geen stages gevonden.", file=sys.stderr)
        return 2

    run_id = f"{int(time.time())}-{os.getpid()}"
    _log({"event": "pipeline_start", "run_id": run_id, "spec": spec_path, "ts": _now()})

    for stage in stages:
        print(f"[pipeline] → {stage.name} ({'gate' if stage.is_gate else 'step'})")
        result = _run_stage(stage, spec_path)
        _log({
            "event": "stage_result",
            "run_id": run_id,
            "stage": stage.name,
            "script": stage.script,
            "returncode": result.returncode,
            "duration_s": result.duration_s,
            "is_gate": stage.is_gate,
            "ts": _now(),
        })
        if not result.success:
            if stage.is_gate:
                print(f"[pipeline] ✗ GATE FAILED: {stage.name} (rc={result.returncode})", file=sys.stderr)
                if result.stderr:
                    print(result.stderr, file=sys.stderr)
                _escalate(spec_path, stage, result)
                _log({"event": "pipeline_gate_failed", "run_id": run_id, "stage": stage.name, "ts": _now()})
                return 1
            print(f"[pipeline] ! non-gate faalde: {stage.name} (rc={result.returncode})", file=sys.stderr)
            if result.stderr:
                print(result.stderr, file=sys.stderr)

    _log({"event": "pipeline_success", "run_id": run_id, "spec": spec_path, "ts": _now()})
    print(f"[pipeline] ✓ Alle gates geslaagd voor {spec_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="ASC-Core pipeline orchestrator")
    parser.add_argument("--spec", required=True, help="Pad naar de spec (JSON)")
    parser.add_argument("--validate-only", action="store_true", help="Alleen valideren, niet uitvoeren")
    args = parser.parse_args()

    if args.validate_only:
        p = Path(args.spec)
        if not p.exists():
            print(f"Spec niet gevonden: {args.spec}", file=sys.stderr)
            return 2
        spec = json.loads(p.read_text(encoding="utf-8"))
        print(json.dumps({"ok": True, "spec_keys": sorted(spec.keys())}, indent=2))
        return 0

    return run_pipeline(args.spec)


if __name__ == "__main__":
    raise SystemExit(main())
