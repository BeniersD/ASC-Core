"""
Fase-2 acceptatietest voor spec_repair.
Gebruik: python -m tests.fase_2.test_spec_repair
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

from factory.roles.spec_repair import repair_file, repair_spec_dict


def _base_spec() -> dict:
    return {
        "task_id": "issue_999", "version": "1.0",
        "criticality_tier": "S2", "function_name": "f",
        "goal": "Voldoende lange goal voor de test.",
        "constraints": ["c1"],
        "verification_assertions": [
            "assert f(1) == 1", "assert f(2) == 2",
            "assert f(0) == 0", "assert f(-1) == -1",
        ],
    }


def test_valid_spec_needs_no_repair():
    spec = _base_spec()
    repaired, actions, flags = repair_spec_dict(spec)
    assert not actions
    assert not flags


def test_adds_missing_criticality_tier():
    spec = _base_spec()
    del spec["criticality_tier"]
    repaired, actions, flags = repair_spec_dict(spec)
    assert repaired["criticality_tier"] == "S2"
    assert any("criticality_tier" in a for a in actions)
    assert not flags


def test_extracts_asserts_from_try_block():
    spec = _base_spec()
    spec["verification_assertions"] = [
        "assert f(1) == 1",
        "try:\n    assert f(2) == 2\nexcept Exception:\n    pass",
        "assert f(0) == 0",
        "assert f(-1) == -1",
    ]
    repaired, actions, flags = repair_spec_dict(spec)
    new = repaired["verification_assertions"]
    assert "assert f(2) == 2" in new
    assert not any(a.strip().startswith("try:") for a in new)
    assert any("try-block" in a for a in actions)


def test_flags_try_block_with_non_assert_code():
    spec = _base_spec()
    spec["verification_assertions"] = [
        "assert f(1) == 1",
        "try:\n    x = f(2)\n    assert x == 2\nexcept Exception:\n    pass",
        "assert f(0) == 0",
        "assert f(-1) == -1",
    ]
    repaired, actions, flags = repair_spec_dict(spec)
    assert any("try-block" in f for f in flags)


def test_flags_too_few_assertions():
    spec = _base_spec()
    spec["verification_assertions"] = ["assert f(1) == 1"]
    repaired, actions, flags = repair_spec_dict(spec)
    assert any("te weinig" in f.lower() for f in flags)


def test_repair_file_writes_and_backs_up():
    spec = _base_spec()
    del spec["criticality_tier"]
    tmpdir = tempfile.mkdtemp(prefix="repair_")
    spec_path = os.path.join(tmpdir, "issue_999.json")
    with open(spec_path, "w") as f:
        json.dump(spec, f)
    result = repair_file(spec_path, dry_run=False)
    assert result.repaired_ok
    assert result.backup_path and os.path.exists(result.backup_path)
    with open(spec_path) as f:
        new = json.load(f)
    assert new["criticality_tier"] == "S2"


def test_repair_file_dry_run_no_write():
    spec = _base_spec()
    del spec["criticality_tier"]
    tmpdir = tempfile.mkdtemp(prefix="repair_")
    spec_path = os.path.join(tmpdir, "issue_999.json")
    with open(spec_path, "w") as f:
        json.dump(spec, f)
    result = repair_file(spec_path, dry_run=True)
    assert result.repaired_ok
    assert result.backup_path is None
    with open(spec_path) as f:
        new = json.load(f)
    assert "criticality_tier" not in new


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
