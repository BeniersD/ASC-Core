"""
ASC-Core — Dry-run (Regel 3, 5)

Draait de review loop tegen een bestaande spec met:
- mock-engineer die de bestaande src/<fn>.py teruggeeft
- echte verifier (G1-G7)
- mock-reviewer (deterministisch, default "ok")

Schrijft audit naar provenance/archive/{task_id}_{timestamp}_{status}.json.
Valideert eerst G0 (schema). Faalt G0 → audit met g0_ok=false, loop skipped.

Gebruik:
  python -m factory.network.dry_run specs/issue_1.json
  python -m factory.network.dry_run --all
  python -m factory.network.dry_run specs/issue_1.json --reviewer fail
"""
from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from factory.network.review_loop import LoopResult, convergeer
from factory.roles.base import Feedback, Role, RoleResult, RoleStatus
from factory.roles.verifier import VerifierRole
from factory.roles.chaos_qa import ChaosQARole
from factory.spec_schema import Spec, SpecValidationError, validate_spec


class _PassThroughEngineer(Role):
    name = "passthrough_engineer"
    tier = 3

    def __init__(self, code: str):
        self.code = code
        self.calls = 0

    def can_handle(self, task): return True

    def execute(self, task):
        self.calls += 1
        if self.calls > 1:
            return RoleResult(
                status=RoleStatus.FAILED,
                feedback=[Feedback(gate_id="engineer", reason="dry-run: geen verbetering mogelijk",
                                   detail="passthrough levert altijd dezelfde code",
                                   suggestion="")],
            )
        return RoleResult(
            status=RoleStatus.OK,
            output={"code": self.code, "provider": "mock", "model": "mock/passthrough"},
        )


class _FixedReviewer(Role):
    name = "fixed_reviewer"
    tier = 3

    def __init__(self, outcome: str = "ok"):
        self.outcome = outcome

    def can_handle(self, task): return True

    def execute(self, task):
        if self.outcome == "ok":
            return RoleResult(status=RoleStatus.OK, output={"rating": "A", "is_optimal": True})
        if self.outcome == "escalate":
            return RoleResult(
                status=RoleStatus.ESCALATE,
                feedback=[Feedback(gate_id="G11", reason="dry-run: reviewer escalates",
                                   detail="", suggestion="")],
            )
        return RoleResult(
            status=RoleStatus.FAILED,
            feedback=[Feedback(gate_id="G11", reason="dry-run: reviewer fails",
                               detail="", suggestion="optimaliseer")],
        )


@dataclass
class DryRunResult:
    spec_path: str
    task_id: str
    g0_ok: bool
    g0_error: str | None
    loop_result: LoopResult | None
    audit_path: str | None
    metadata: dict[str, Any] = field(default_factory=dict)


def _spec_to_dict(spec: Spec) -> dict[str, Any]:
    return {
        "task_id": spec.task_id,
        "version": spec.version,
        "criticality_tier": spec.criticality_tier,
        "function_name": spec.function_name,
        "goal": spec.goal,
        "constraints": list(spec.constraints),
        "verification_assertions": list(spec.verification_assertions),
    }


def _write_audit(task_id: str, audit: dict, output_dir: str = "provenance/archive") -> str:
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    status = audit.get("status", "unknown")
    path = os.path.join(output_dir, f"{task_id}_{timestamp}_{status}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2, ensure_ascii=False)
    return path


def dry_run(spec_path: str, reviewer_outcome: str = "ok", with_chaos: bool = False) -> DryRunResult:
    """Voert de dry-run uit voor één spec."""
    with open(spec_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    task_id = raw.get("task_id", Path(spec_path).stem)

    # G0 — schema validatie
    try:
        spec = validate_spec(raw)
    except SpecValidationError as e:
        audit = {
            "spec_path": spec_path,
            "task_id": task_id,
            "g0_ok": False,
            "g0_error": str(e),
            "loop": {"status": "skipped_g0_failed"},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        path = _write_audit(task_id, audit)
        return DryRunResult(
            spec_path=spec_path, task_id=task_id, g0_ok=False,
            g0_error=str(e), loop_result=None, audit_path=path,
        )

    # Code zoeken
    code_path = f"src/{spec.function_name}.py"
    if not os.path.exists(code_path):
        audit = {
            "spec_path": spec_path,
            "task_id": task_id,
            "g0_ok": True,
            "g0_error": None,
            "loop": {"status": "skipped_no_code", "expected": code_path},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        path = _write_audit(task_id, audit)
        return DryRunResult(
            spec_path=spec_path, task_id=task_id, g0_ok=True,
            g0_error=None, loop_result=None, audit_path=path,
            metadata={"missing_code": code_path},
        )

    with open(code_path, "r", encoding="utf-8") as f:
        existing_code = f.read()

    # Loop draaien
    loop_result = convergeer(
        _spec_to_dict(spec),
        _PassThroughEngineer(existing_code),
        VerifierRole(),
        _FixedReviewer(reviewer_outcome),
        chaos=ChaosQARole() if with_chaos else None,
        max_iteraties=2,
    )

    audit = {
        "spec_path": spec_path,
        "task_id": task_id,
        "g0_ok": True,
        "g0_error": None,
        "loop": loop_result.audit,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    path = _write_audit(task_id, audit)

    return DryRunResult(
        spec_path=spec_path, task_id=task_id, g0_ok=True,
        g0_error=None, loop_result=loop_result, audit_path=path,
        metadata={"code_path": code_path},
    )


def _print_result(r: DryRunResult) -> None:
    if not r.g0_ok:
        print(f"  G0 FAIL  {r.task_id:14s}  {r.g0_error}")
        return
    if r.loop_result is None:
        print(f"  G0 PASS  {r.task_id:14s}  geen code ({r.metadata.get('missing_code', '-')})")
        return
    status = r.loop_result.status.value
    gates = []
    for it in r.loop_result.audit["iterations"]:
        gates.append(f"iter{it['iteration']}:v={it['verifier_status']}")
    print(f"  G0 PASS  {r.task_id:14s}  loop={status:9s}  {' '.join(gates)}")


def main() -> int:
    import glob

    args = sys.argv[1:]
    reviewer_outcome = "ok"
    with_chaos = "--chaos" in args
    if with_chaos:
        args = [a for a in args if a != "--chaos"]
    if "--reviewer" in args:
        idx = args.index("--reviewer")
        reviewer_outcome = args[idx + 1]
        args = args[:idx] + args[idx + 2:]

    if "--all" in args:
        specs = sorted(glob.glob("specs/*.json"))
        print(f"=== Dry-run over {len(specs)} specs ===\n")
        results = [dry_run(p, reviewer_outcome, with_chaos=with_chaos) for p in specs]
        for r in results:
            _print_result(r)
        g0_pass = sum(1 for r in results if r.g0_ok)
        loop_ok = sum(1 for r in results if r.loop_result and r.loop_result.ok)
        print(f"\nSamenvatting:")
        print(f"  G0 pass:    {g0_pass}/{len(results)}")
        print(f"  Loop OK:    {loop_ok}/{len(results)}")
        print(f"  Audits:     provenance/archive/")
        return 0

    if not args:
        print("Gebruik: python -m factory.network.dry_run <spec.json> [--all] [--reviewer ok|fail|escalate]")
        return 2

    spec_path = args[0]
    result = dry_run(spec_path, reviewer_outcome, with_chaos=with_chaos)
    print(f"=== Dry-run: {spec_path} ===")
    print(f"  task_id:      {result.task_id}")
    print(f"  G0:           {'PASS' if result.g0_ok else 'FAIL: ' + (result.g0_error or '')}")
    if result.loop_result:
        print(f"  loop status:  {result.loop_result.status.value}")
        print(f"  iteraties:    {result.loop_result.iterations}")
        print(f"  duur:         {result.loop_result.duration_ms:.1f}ms")
    print(f"  audit:        {result.audit_path}")
    return 0 if result.loop_result and result.loop_result.ok else 1


if __name__ == "__main__":
    sys.exit(main())
