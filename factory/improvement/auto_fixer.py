"""
ASC-Core — Auto Fixer (P6: zelfcorrectie)

Na elke batch: detecteert failures, classificeert, past juiste fix toe.
Geen menselijke tussenkomst voor bekende fouttypes.
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from factory.network.assertion_generator import generate_for_spec
from factory.spec_schema import SpecValidationError, validate_file


def _classify_failure(task_id: str) -> str:
    """Bepaal de faalcategorie voor een spec."""
    spec_path = f"specs/{task_id}.json"
    if not os.path.exists(spec_path):
        return "no_spec"
    try:
        spec = validate_file(spec_path)
    except SpecValidationError as e:
        err = str(e).lower()
        if "placeholder" in err:
            return "g0_placeholder"
        if "verification_assertions" in err:
            return "g0_too_few_assertions"
        if "criticality_tier" in err:
            return "g0_missing_tier"
        if "function_name" in err:
            return "g0_missing_function"
        return "g0_other"
    code_path = f"src/{spec.function_name}.py"
    if not os.path.exists(code_path):
        return "no_code"
    return "code_fails_gates"


def _fix_placeholder(spec_path: str) -> bool:
    """Strip placeholder-assertions, behoud de rest."""
    spec = json.loads(Path(spec_path).read_text())
    placeholders = {"assert True", "assert False", "assert 1", "assert 0"}
    echte = [a for a in spec.get("verification_assertions", []) if a.strip() not in placeholders]
    if len(echte) == len(spec.get("verification_assertions", [])):
        return False
    if len(echte) < 1:
        return False
    _backup(spec_path)
    spec["verification_assertions"] = echte
    Path(spec_path).write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    return True


def _fix_too_few_assertions(spec_path: str) -> bool:
    """Genereer assertions uit bestaande code."""
    result = generate_for_spec(spec_path, n=5)
    if result.get("status") != "ok":
        return False
    spec = json.loads(Path(spec_path).read_text())
    _backup(spec_path)
    spec["verification_assertions"] = result["assertions"]
    Path(spec_path).write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    return True


def _fix_missing_tier(spec_path: str) -> bool:
    """Voeg criticality_tier=S2 toe."""
    spec = json.loads(Path(spec_path).read_text())
    if spec.get("criticality_tier") in ("S0", "S1", "S2", "S3"):
        return False
    _backup(spec_path)
    spec["criticality_tier"] = "S2"
    Path(spec_path).write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    return True


def _backup(spec_path: str) -> None:
    archive = Path("specs/archive")
    archive.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = Path(spec_path).stem
    (archive / f"{name}_{ts}_pre_autofix.json").write_text(Path(spec_path).read_text())


def fix_spec(task_id: str) -> dict:
    """Detecteer + fix een spec. Retourneert resultaat-dict."""
    category = _classify_failure(task_id)
    spec_path = f"specs/{task_id}.json"

    fixers = {
        "g0_placeholder": _fix_placeholder,
        "g0_too_few_assertions": _fix_too_few_assertions,
        "g0_missing_tier": _fix_missing_tier,
    }

    if category in fixers:
        fixed = fixers[category](spec_path)
        return {"task_id": task_id, "category": category, "fixed": fixed,
                "reason": "auto-fix toegepast" if fixed else "auto-fix faalde"}
    return {"task_id": task_id, "category": category, "fixed": False,
            "reason": f"geen auto-fix voor categorie {category}"}


def run_auto_fix(only: list[str] | None = None) -> list[dict]:
    """Detecteer + fix alle failures in de laatste batch."""
    batch_files = sorted(glob.glob("metrics/batch_*.json"))
    if not batch_files:
        return []
    batch = json.loads(Path(batch_files[-1]).read_text())
    failures = [r["task_id"] for r in batch["results"]
                if r["status"] in ("g0_failed", "no_code", "escalate")]

    if only:
        failures = [t for t in failures if t in only]

    print(f"=== Auto-fix: {len(failures)} failures ===\n")
    results = []
    for tid in failures:
        r = fix_spec(tid)
        results.append(r)
        status = "FIXED" if r["fixed"] else "SKIP"
        print(f"{tid:14s} {status:6s} [{r['category']}] {r['reason']}")

    fixed_count = sum(1 for r in results if r["fixed"])
    print(f"\n=== {fixed_count}/{len(results)} automatisch gefixt ===")
    return results


if __name__ == "__main__":
    import sys
    only = None
    if len(sys.argv) > 1 and sys.argv[1].startswith("--only="):
        only = sys.argv[1].split("=", 1)[1].split(",")
    run_auto_fix(only=only)
