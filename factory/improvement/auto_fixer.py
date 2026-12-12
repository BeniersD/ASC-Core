"""
ASC-Core — Auto Fixer (P6: zelfcorrectie)

Detecteert + fixt G0-failures automatisch.
Uitgebreid met: placeholder-strip, assertion-generator, criticality-tier.
"""
from __future__ import annotations

import glob
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from factory.network.assertion_generator import generate_for_spec
from factory.spec_schema import SpecValidationError, validate_file


def _classify(spec_path: str) -> str:
    if not os.path.exists(spec_path):
        return "no_spec"
    try:
        spec = validate_file(spec_path)
    except SpecValidationError as e:
        err = str(e).lower()
        if "placeholder" in err:
            return "g0_placeholder"
        if "verification_assertions" in err:
            return "g0_too_few"
        if "criticality_tier" in err:
            return "g0_missing_tier"
        if "function_name" in err:
            return "g0_missing_function"
        return "g0_other"
    code_path = f"src/{spec.function_name}.py"
    if not os.path.exists(code_path):
        return "no_code"
    return "code_ok"


def _backup(path: str) -> None:
    archive = Path("specs/archive")
    archive.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = Path(path).stem
    (archive / f"{name}_{ts}_pre_autofix.json").write_text(Path(path).read_text())


def _fix_placeholder(spec_path: str) -> bool:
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


def _fix_too_few(spec_path: str) -> bool:
    result = generate_for_spec(spec_path, n=5)
    if result.get("status") != "ok":
        return False
    spec = json.loads(Path(spec_path).read_text())
    _backup(spec_path)
    spec["verification_assertions"] = result["assertions"]
    Path(spec_path).write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    return True


def _fix_missing_tier(spec_path: str) -> bool:
    spec = json.loads(Path(spec_path).read_text())
    if spec.get("criticality_tier") in ("S0", "S1", "S2", "S3"):
        return False
    _backup(spec_path)
    spec["criticality_tier"] = "S2"
    Path(spec_path).write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    return True


_FIXERS = {
    "g0_placeholder": _fix_placeholder,
    "g0_too_few": _fix_too_few,
    "g0_missing_tier": _fix_missing_tier,
}


def fix_spec(task_id: str) -> dict:
    spec_path = f"specs/{task_id}.json"
    category = _classify(spec_path)
    if category in _FIXERS:
        fixed = _FIXERS[category](spec_path)
        return {"task_id": task_id, "category": category, "fixed": fixed}
    return {"task_id": task_id, "category": category, "fixed": False,
            "reason": f"geen auto-fix voor {category}"}


def run_auto_fix(only: list[str] | None = None) -> list[dict]:
    batch_files = sorted(glob.glob("metrics/batch_*.json"))
    if not batch_files:
        return []
    batch = json.loads(Path(batch_files[-1]).read_text())
    failures = [r["task_id"] for r in batch["results"] if r["status"] != "ok"]
    if only:
        failures = [t for t in failures if t in only]

    print(f"=== Auto-fix: {len(failures)} failures ===")
    results = []
    for tid in failures:
        r = fix_spec(tid)
        results.append(r)
        status = "FIXED" if r["fixed"] else "SKIP"
        print(f"  {tid:14s} {status:6s} [{r['category']}] {r.get('reason', '')}")

    fixed = sum(1 for r in results if r["fixed"])
    print(f"\n=== {fixed}/{len(results)} automatisch gefixt ===")
    return results


if __name__ == "__main__":
    import sys
    only = None
    for arg in sys.argv[1:]:
        if arg.startswith("--only="):
            only = arg.split("=", 1)[1].split(",")
    run_auto_fix(only=only)
