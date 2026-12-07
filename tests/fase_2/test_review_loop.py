"""
Fase-2 acceptatietest voor de review loop (Regel 1, 3, 5, 9).
Gebruik: python -m tests.fase_2.test_review_loop
"""
from __future__ import annotations

import sys

from factory.network.review_loop import convergeer
from factory.roles.base import Feedback, Role, RoleResult, RoleStatus
from factory.roles.verifier import VerifierRole


class MockEngineer(Role):
    name = "mock_engineer"
    tier = 3

    def __init__(self, codes: list[str], fail_on_calls: list[int] | None = None):
        self.codes = codes
        self.fail_on_calls = fail_on_calls or []
        self.calls = 0

    def can_handle(self, task): return True

    def execute(self, task):
        self.calls += 1
        if (self.calls - 1) in self.fail_on_calls:
            return RoleResult(
                status=RoleStatus.FAILED,
                feedback=[Feedback(gate_id="engineer", reason="mock failure", detail="", suggestion="")],
            )
        idx = min(self.calls - 1, len(self.codes) - 1)
        return RoleResult(
            status=RoleStatus.OK,
            output={"code": self.codes[idx], "provider": "mock", "model": f"mock/engineer-{self.calls}"},
        )


class MockReviewer(Role):
    name = "mock_reviewer"
    tier = 3

    def __init__(self, outcomes: list[str]):
        self.outcomes = outcomes
        self.calls = 0

    def can_handle(self, task): return True

    def execute(self, task):
        idx = min(self.calls, len(self.outcomes) - 1)
        self.calls += 1
        outcome = self.outcomes[idx]
        if outcome == "ok":
            return RoleResult(status=RoleStatus.OK, output={"rating": "A", "is_optimal": True})
        if outcome == "escalate":
            return RoleResult(
                status=RoleStatus.ESCALATE,
                feedback=[Feedback(gate_id="G11", reason="mock escalate", detail="", suggestion="")],
            )
        return RoleResult(
            status=RoleStatus.FAILED,
            output={"rating": "B"},
            feedback=[Feedback(gate_id="G11", reason="mock fail",
                               detail="niet optimaal", suggestion="optimaliseer")],
        )


SPEC = {
    "task_id": "test_001", "version": "1.0", "criticality_tier": "S2",
    "function_name": "add", "goal": "Telt twee getallen op.",
    "constraints": ["moet floats accepteren"],
    "verification_assertions": [
        "assert add(1, 2) == 3", "assert add(0, 0) == 0",
        "assert add(-1, 1) == 0", "assert add(10, 20) == 30",
    ],
}
GOOD_CODE = "def add(a: float, b: float) -> float:\n    return a + b"
BAD_CODE = "def add(a: float, b: float) -> float:\n    return a - b"


def test_happy_path():
    result = convergeer(SPEC, MockEngineer([GOOD_CODE]), VerifierRole(), MockReviewer(["ok"]))
    assert result.ok, f"status={result.status}"
    assert result.iterations == 1
    assert result.code == GOOD_CODE
    assert result.audit["status"] == "ok"


def test_verifier_fail_then_recover():
    result = convergeer(SPEC, MockEngineer([BAD_CODE, GOOD_CODE]),
                        VerifierRole(), MockReviewer(["ok"]))
    assert result.ok, f"status={result.status}"
    assert result.iterations == 2
    assert result.audit["iterations"][0]["verifier_status"] == "failed"
    assert result.audit["iterations"][1]["verifier_status"] == "passed"


def test_reviewer_fail_then_recover():
    result = convergeer(SPEC, MockEngineer([GOOD_CODE]),
                        VerifierRole(), MockReviewer(["fail", "ok"]))
    assert result.ok, f"status={result.status}"
    assert result.iterations == 2
    assert result.audit["iterations"][0]["reviewer_status"] == "failed"
    assert result.audit["iterations"][1]["reviewer_status"] == "passed"


def test_max_iterations_reached():
    result = convergeer(SPEC, MockEngineer([BAD_CODE]),
                        VerifierRole(), MockReviewer(["ok"]), max_iteraties=3)
    assert not result.ok
    assert result.status == RoleStatus.ESCALATE
    assert result.iterations == 3


def test_reviewer_escalate():
    result = convergeer(SPEC, MockEngineer([GOOD_CODE]),
                        VerifierRole(), MockReviewer(["escalate"]))
    assert not result.ok
    assert result.status == RoleStatus.ESCALATE
    assert result.iterations == 1


def test_audit_has_content_hash():
    result = convergeer(SPEC, MockEngineer([GOOD_CODE]),
                        VerifierRole(), MockReviewer(["ok"]))
    assert result.ok
    assert len(result.audit["spec_hash"]) == 64
    assert len(result.audit["final_code_hash"]) == 64


def test_hash_is_reproducible():
    """Regel 5: dezelfde spec + code geeft dezelfde hash."""
    r1 = convergeer(SPEC, MockEngineer([GOOD_CODE]), VerifierRole(), MockReviewer(["ok"]))
    r2 = convergeer(SPEC, MockEngineer([GOOD_CODE]), VerifierRole(), MockReviewer(["ok"]))
    assert r1.audit["spec_hash"] == r2.audit["spec_hash"]
    assert r1.audit["final_code_hash"] == r2.audit["final_code_hash"]


def test_engineer_fail_then_recover():
    """Engineer faalt, dan lukt het. Loop moet doorgaan."""
    eng = MockEngineer([GOOD_CODE], fail_on_calls=[0])
    result = convergeer(SPEC, eng, VerifierRole(), MockReviewer(["ok"]))
    assert result.ok, f"status={result.status}"
    assert result.iterations == 2
    assert result.audit["iterations"][0]["verifier_status"] == "skipped"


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
