"""
Fase-2 acceptatietest voor dry_run.
Gebruik: python -m tests.fase_2.test_dry_run
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

from factory.network.dry_run import dry_run


def _make_spec(assertions_count: int, with_code: bool = True) -> tuple[str, str]:
    """Maakt een tijdelijke spec + eventueel bijbehorende code."""
    spec = {
        "task_id": "task_9999", "version": "1.0", "criticality_tier": "S2",
        "function_name": "dryrun_add",
        "goal": "Telt twee floats op, voor dry-run test.",
        "constraints": ["moet floats accepteren"],
        "verification_assertions": [
            f"assert dryrun_add({i}, {i}) == {i*2}" for i in range(assertions_count)
        ],
    }
    tmpdir = tempfile.mkdtemp(prefix="dryrun_")
    spec_path = os.path.join(tmpdir, "spec.json")
    with open(spec_path, "w") as f:
        json.dump(spec, f)

    code_path = "src/dryrun_add.py"
    if with_code and not os.path.exists(code_path):
        os.makedirs("src", exist_ok=True)
        with open(code_path, "w") as f:
            f.write("def dryrun_add(a: float, b: float) -> float:\n    return a + b\n")

    return spec_path, code_path


def _cleanup(code_path: str):
    if os.path.exists(code_path):
        os.remove(code_path)


def test_dry_run_writes_audit_on_g0_pass():
    spec_path, code_path = _make_spec(4)
    try:
        result = dry_run(spec_path)
        assert result.g0_ok, f"G0 faalde onverwacht: {result.g0_error}"
        assert result.loop_result is not None
        assert result.loop_result.ok, f"loop faalde: {result.loop_result.status}"
        assert result.audit_path and os.path.exists(result.audit_path)
        with open(result.audit_path) as f:
            audit = json.load(f)
        assert audit["g0_ok"] is True
        assert audit["loop"]["status"] == "ok"
        assert "spec_hash" in audit["loop"]
        assert "final_code_hash" in audit["loop"]
    finally:
        _cleanup(code_path)


def test_dry_run_g0_fail_writes_audit():
    spec_path, code_path = _make_spec(1)  # te weinig assertions
    try:
        result = dry_run(spec_path)
        assert not result.g0_ok
        assert result.g0_error and "verification_assertions" in result.g0_error
        assert result.audit_path and os.path.exists(result.audit_path)
        with open(result.audit_path) as f:
            audit = json.load(f)
        assert audit["g0_ok"] is False
        assert audit["loop"]["status"] == "skipped_g0_failed"
    finally:
        _cleanup(code_path)


def test_dry_run_missing_code_writes_audit():
    spec_path, _ = _make_spec(4, with_code=False)
    # Zorg dat er geen src/dryrun_add.py bestaat
    if os.path.exists("src/dryrun_add.py"):
        os.remove("src/dryrun_add.py")
    result = dry_run(spec_path)
    assert result.g0_ok
    assert result.loop_result is None
    assert result.metadata.get("missing_code") == "src/dryrun_add.py"
    assert result.audit_path and os.path.exists(result.audit_path)
    with open(result.audit_path) as f:
        audit = json.load(f)
    assert audit["loop"]["status"] == "skipped_no_code"


def test_audit_is_reproducible_hash():
    """Regel 5: dezelfde spec + code geeft dezelfde final_code_hash."""
    spec_path, code_path = _make_spec(4)
    try:
        r1 = dry_run(spec_path)
        r2 = dry_run(spec_path)
        assert r1.loop_result and r2.loop_result
        assert r1.loop_result.audit["spec_hash"] == r2.loop_result.audit["spec_hash"]
        assert r1.loop_result.audit["final_code_hash"] == r2.loop_result.audit["final_code_hash"]
    finally:
        _cleanup(code_path)


def main():
    tests = [(n, fn) for n, fn in globals().items()
             if n.startswith("test_") and callable(fn)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except AssertionError as e:
            print(f"FAIL  {name}: {e}")
            failed += 1
    print(f"\n{len(tests) - failed}/{len(tests)} tests geslaagd")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
