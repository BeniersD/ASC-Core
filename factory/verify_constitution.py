#!/usr/bin/env python3
"""
Constitution verifier.

Controleert of de repo de grondwet respecteert:
- Regel 2: geen goalpost-moving (kwaliteitsdrempels niet verlaagd)
- Regel 6: geen continue-on-error in PASS/FAIL-gates
- Regel 7: geen git merge -X theirs / -X ours

Faalt hard (exit 1) bij een schending. Wordt aangeroepen door de workflow
vóór de pipeline start.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS_DIR = REPO_ROOT / ".github" / "workflows"
EVOLUTION_LOG = REPO_ROOT / "org" / "evolution_log.md"
CONSTITUTION = REPO_ROOT / "CONSTITUTION.md"
RATIFICATIONS = REPO_ROOT / "org" / "ratifications.json"
STATE_DIR = REPO_ROOT / "factory" / "state"
AUDIT_LOG = STATE_DIR / "constitution_checks.jsonl"
VIOLATIONS_OUT = STATE_DIR / "constitution_violations.json"

THRESHOLD_RULES = {
    "target_mutation_score_pct": 70.0,
    "target_coverage_pct": 80.0,
}

# Patronen in YAML-tekst (na comment-strip).
FORBIDDEN_PATTERNS = [
    (
        re.compile(r"continue-on-error\s*:\s*true", re.IGNORECASE),
        "continue-on-error: true in workflow",
        "grondwet regel 6",
    ),
    (
        re.compile(r"-X\s+theirs\b"),
        "git merge -X theirs",
        "grondwet regel 7",
    ),
    (
        re.compile(r"-X\s+ours\b"),
        "git merge -X ours",
        "grondwet regel 7",
    ),
]

# Workflows waar continue-on-error op een rapportage-/collectiestap staat.
# Deze stappen zijn GEEN PASS/FAIL-gates — de gates staan in dezelfde workflow
# maar op andere stappen. Zie AUTONOMY_BOUNDARIES.md.
ALLOW_CONTINUE_ON_ERROR_IN = {
    "batch_run_parallel.yml": "download-artifact + summary zijn collectie, geen gate",
    "03_dev_factory.yml": "download-artifact in fast-release-merge is collectie",
}


@dataclass
class Violation:
    kind: str
    location: str
    detail: str
    rule: str


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _log_check(result: dict) -> None:
    AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(result, sort_keys=True) + "\n")


def _load_ratifications() -> set[str]:
    if not RATIFICATIONS.exists():
        return set()
    try:
        data = json.loads(RATIFICATIONS.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "ratified" in data:
            return set(data["ratified"].keys())
        if isinstance(data, list):
            return {item.get("key") for item in data if item.get("key")}
    except Exception:
        pass
    return set()


def _strip_yaml_comments(text: str) -> str:
    """Verwijdert YAML commentaar (regel + inline) buiten quotes.

    Behoudt regeleinde zodat line_nummers kloppen.
    """
    out = []
    for line in text.splitlines():
        in_single = False
        in_double = False
        result = []
        for ch in line:
            if ch == "'" and not in_double:
                in_single = not in_single
            elif ch == '"' and not in_single:
                in_double = not in_double
            elif ch == '#' and not in_single and not in_double:
                break
            result.append(ch)
        out.append(''.join(result))
    return '\n'.join(out)


def _scan_workflows() -> list[Violation]:
    violations: list[Violation] = []
    if not WORKFLOWS_DIR.exists():
        return violations
    for yml in sorted(WORKFLOWS_DIR.glob("*.y*ml")):
        raw = yml.read_text(encoding="utf-8", errors="replace")
        text = _strip_yaml_comments(raw)
        for pattern, msg, rule in FORBIDDEN_PATTERNS:
            is_coe = msg.startswith("continue-on-error")
            if is_coe and yml.name in ALLOW_CONTINUE_ON_ERROR_IN:
                continue
            for m in pattern.finditer(text):
                line_no = text[:m.start()].count("\n") + 1
                violations.append(Violation(
                    kind="forbidden_pattern",
                    location=f"{yml.relative_to(REPO_ROOT)}:{line_no}",
                    detail=msg,
                    rule=rule,
                ))
    return violations


def _scan_evolution_log() -> list[Violation]:
    violations: list[Violation] = []
    if not EVOLUTION_LOG.exists():
        return violations
    text = EVOLUTION_LOG.read_text(encoding="utf-8", errors="replace")
    ratified = _load_ratifications()
    for key, minimum in THRESHOLD_RULES.items():
        pattern = re.compile(rf"{re.escape(key)}\s*[:=]\s*([0-9]+(?:\.[0-9]+)?)")
        matches = pattern.findall(text)
        if not matches:
            continue
        latest = float(matches[-1])
        if latest < minimum and key not in ratified:
            violations.append(Violation(
                kind="threshold_lowered",
                location=str(EVOLUTION_LOG.relative_to(REPO_ROOT)),
                detail=f"{key}={latest} lager dan minimum {minimum}, niet geratificeerd",
                rule="grondwet regel 2 (geen goalpost-moving)",
            ))
    return violations


def _scan_constitution() -> list[Violation]:
    violations: list[Violation] = []
    if not CONSTITUTION.exists():
        violations.append(Violation(
            kind="missing_doc",
            location="CONSTITUTION.md",
            detail="Grondwet niet gevonden in repo-root",
            rule="grondwet bestaat",
        ))
        return violations
    text = CONSTITUTION.read_text(encoding="utf-8", errors="replace")
    for required in ["Regel 1", "Regel 2", "Regel 6", "Regel 7"]:
        if required not in text:
            violations.append(Violation(
                kind="missing_rule",
                location="CONSTITUTION.md",
                detail=f"{required} niet aanwezig in grondwet",
                rule="grondwet integriteit",
            ))
    return violations


def run() -> int:
    violations: list[Violation] = []
    violations.extend(_scan_constitution())
    violations.extend(_scan_workflows())
    violations.extend(_scan_evolution_log())
    result = {
        "event": "constitution_check",
        "ok": len(violations) == 0,
        "violation_count": len(violations),
        "violations": [v.__dict__ for v in violations],
        "ts": _now(),
    }
    _log_check(result)
    if violations:
        print(f"[verify_constitution] ✗ {len(violations)} schending(en):", file=sys.stderr)
        for v in violations:
            print(f"  - [{v.kind}] {v.location}: {v.detail} ({v.rule})", file=sys.stderr)
        VIOLATIONS_OUT.parent.mkdir(parents=True, exist_ok=True)
        VIOLATIONS_OUT.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
        return 1
    print("[verify_constitution] ✓ Geen schendingen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())