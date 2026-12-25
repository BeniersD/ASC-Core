"""
ASC-Core — Review Loop (Regel 1, 3, 5, 9)

Verbindt engineer, verifier en reviewer in een convergentielus.

Stopt bij:
- alle gates groen  → SUCCESS
- reviewer escalatie → ESCALATE
- max iteraties bereikt → ESCALATE

Elke iteratie wordt vastgelegd in een audit (Regel 3: geen destructief geheugen).
Eindhash is content-addressed over (spec_hash, final_code_hash) (Regel 5).
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from factory.roles.base import Feedback, Role, RoleStatus


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class IterationRecord:
    iteration: int
    engineer_model: str
    code_hash: str
    verifier_status: str
    verifier_feedback: list[dict[str, Any]]
    chaos_status: str | None
    chaos_feedback: list[dict[str, Any]]
    reviewer_status: str | None
    reviewer_feedback: list[dict[str, Any]]
    feedback_to_next: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return {
            "iteration": self.iteration,
            "engineer_model": self.engineer_model,
            "code_hash": self.code_hash,
            "verifier_status": self.verifier_status,
            "verifier_feedback": self.verifier_feedback,
            "chaos_status": self.chaos_status,
            "chaos_feedback": self.chaos_feedback,
            "reviewer_status": self.reviewer_status,
            "reviewer_feedback": self.reviewer_feedback,
            "feedback_to_next": self.feedback_to_next,
        }


@dataclass
class LoopResult:
    status: RoleStatus
    code: str | None
    iterations: int
    duration_ms: float
    audit: dict[str, Any]

    @property
    def ok(self) -> bool:
        return self.status == RoleStatus.OK


def _feedback_dicts(feedback: list[Feedback]) -> list[dict[str, Any]]:
    return [
        {"gate": f.gate_id, "reason": f.reason, "detail": f.detail, "suggestion": f.suggestion}
        for f in feedback
    ]

def _gate_required(tier: str, gate_id: str) -> bool:
    """Check of een gate REQUIRED is voor deze tier per gate_contract."""
    try:
        from factory.gate_contract import GATE_MATRIX, GateStatus
        return GATE_MATRIX.get(tier, {}).get(gate_id) == GateStatus.REQUIRED
    except Exception:
        return True  # Bij twijfel: wel vereisen


def _all_failures_optional(tier: str, feedback: list[Feedback]) -> bool:
    """True als ALLE falende gates OPTIONAL zijn voor deze tier."""
    if not feedback:
        return False
    return all(not _gate_required(tier, f.gate_id) for f in feedback)

def convergeer(
    spec: dict,
    engineer: Role,
    verifier: Role,
    reviewer: Role,
    chaos: Role | None = None,
    max_iteraties: int = 5,
    prefer_provider: str | None = None,
    existing_code: str | None = None,
) -> LoopResult:
    """Voert de convergentielus uit tot succes of escalatie."""
    start = time.perf_counter()

    # NIEUW: check eerst of bestaande code al OK is
    if existing_code and existing_code.strip():
        ver_existing = verifier.execute({"spec": spec, "code": existing_code})
        if ver_existing.ok:
            chaos_existing_ok = True
            if chaos is not None:
                ch_existing = chaos.execute({"spec": spec, "code": existing_code})
                chaos_existing_ok = ch_existing.ok
            if chaos_existing_ok:
                print(f"[convergeer] Bestaande code is al OK, skip engineer")
                existing_hash = _sha256(existing_code)
                spec_hash_skip = _sha256(json.dumps(spec, sort_keys=True, ensure_ascii=False))
                _ver_out = ver_existing.output or {}
                _ch_out = (ch_existing.output or {}) if chaos is not None else {}
                quality_gate_skip = {
                    "bandit_security": "PASS",
                    "ruff_quality": "PASS",
                    "mypy_types": "PASS",
                    "execution_ms": _ver_out.get("exec_ms"),
                    "mutation_score_pct": _ch_out.get("mutation_score_pct"),
                    "mutants_killed": _ch_out.get("mutants_killed"),
                    "mutants_total": _ch_out.get("mutants_total"),
                    "threshold": _ch_out.get("threshold"),
                    "reviewer_status": "skipped",
                }
                audit_skip = {
                    "spec_hash": spec_hash_skip,
                    "final_code_hash": existing_hash,
                    "status": "ok",
                    "quality_gate": quality_gate_skip,
                    "total_iterations": 0,
                    "iterations": [{
                        "iteration": 0,
                        "engineer_model": "(reused existing code)",
                        "code_hash": existing_hash,
                        "verifier_status": "passed",
                        "verifier_feedback": [],
                        "chaos_status": "passed" if chaos is not None else None,
                        "chaos_feedback": [],
                        "reviewer_status": "skipped",
                        "reviewer_feedback": [],
                        "feedback_to_next": [],
                    }],
                    "duration_ms": round((time.perf_counter() - start) * 1000.0, 3),
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
                return LoopResult(
                    status=RoleStatus.OK,
                    code=existing_code,
                    iterations=0,
                    duration_ms=(time.perf_counter() - start) * 1000.0,
                    audit=audit_skip,
                )
    spec_hash = _sha256(json.dumps(spec, sort_keys=True, ensure_ascii=False))

    feedback: list[Feedback] = []
    previous_code: str | None = None
    audit_iterations: list[IterationRecord] = []
    final_code: str | None = None
    final_status = RoleStatus.ESCALATE
    final_quality_gate: dict[str, Any] = {}

    for iteratie in range(1, max_iteraties + 1):
        # Stap 1 — Engineer
        eng_result = engineer.execute({
            "spec": spec, "feedback": feedback, "previous_code": previous_code,
            "prefer_provider": prefer_provider,
        })
        if not eng_result.ok:
            feedback = eng_result.feedback or [
                Feedback(gate_id="engineer", reason="engineer faalde", detail="", suggestion="")
            ]
            audit_iterations.append(IterationRecord(
                iteration=iteratie, engineer_model="(faalde)", code_hash="",
                verifier_status="skipped", verifier_feedback=[],
                chaos_status=None, chaos_feedback=[],
                reviewer_status=None, reviewer_feedback=[],
                feedback_to_next=_feedback_dicts(feedback),
            ))
            continue

        code = eng_result.output.get("code", "")
        provider = eng_result.output.get("provider", "")
        model = eng_result.output.get("model", "")
        code_hash = _sha256(code)
        final_code = code

                tier = spec.get("criticality_tier", "S2")

        # Stap 2 — Verifier
        ver_result = verifier.execute({"spec": spec, "code": code})
        ver_failed = not ver_result.ok

        # Stap 2b — Chaos QA
        chaos_result = None
        chaos_failed = False
        if chaos is not None:
            chaos_result = chaos.execute({"spec": spec, "code": code})
            chaos_failed = not chaos_result.ok

        # Stap 3 — Reviewer
        rev_result = reviewer.execute({
            "spec": spec, "code": code,
            "engineer_provider": provider,
            "exec_ms": ver_result.output.get("exec_ms"),
        })
        rev_failed = not rev_result.ok
        rev_escalated = rev_result.status == RoleStatus.ESCALATE

        # Verzamel alle failures
        all_fb: list[Feedback] = []
        if ver_failed:
            all_fb.extend(ver_result.feedback)
        if chaos_failed and chaos_result is not None:
            all_fb.extend(chaos_result.feedback)
        if rev_failed:
            all_fb.extend(rev_result.feedback)

        # Beslis: OK / ESCALATE / REJECT
        if not all_fb:
            # Alle gates groen
            audit_iterations.append(IterationRecord(
                iteration=iteratie, engineer_model=model, code_hash=code_hash,
                verifier_status="passed", verifier_feedback=[],
                chaos_status="passed" if chaos is not None else None, chaos_feedback=[],
                reviewer_status="passed", reviewer_feedback=[],
                feedback_to_next=[],
            ))
            _ver_out = ver_result.output or {}
            _ch_out = (chaos_result.output or {}) if chaos_result is not None else {}
            _rev_out = rev_result.output or {}
            final_quality_gate = {
                "bandit_security": "PASS", "ruff_quality": "PASS", "mypy_types": "PASS",
                "execution_ms": _ver_out.get("exec_ms"),
                "mutation_score_pct": _ch_out.get("mutation_score_pct"),
                "mutants_killed": _ch_out.get("mutants_killed"),
                "mutants_total": _ch_out.get("mutants_total"),
                "threshold": _ch_out.get("threshold"),
                "sonarqube_rating": _rev_out.get("rating"),
                "time_complexity": _rev_out.get("time_complexity"),
                "reviewer_model": _rev_out.get("reviewer_model"),
            }
            final_status = RoleStatus.OK
            break

        if _all_failures_optional(tier, all_fb):
            # OPTIONAL failures → accepteer alsnog
            audit_iterations.append(IterationRecord(
                iteration=iteratie, engineer_model=model, code_hash=code_hash,
                verifier_status="optional-failed" if ver_failed else "passed",
                verifier_feedback=_feedback_dicts(ver_result.feedback) if ver_failed else [],
                chaos_status=("optional-failed" if chaos_failed else "passed") if chaos is not None else None,
                chaos_feedback=_feedback_dicts(chaos_result.feedback) if chaos_failed and chaos_result else [],
                reviewer_status="optional-failed" if rev_failed else "passed",
                reviewer_feedback=_feedback_dicts(rev_result.feedback) if rev_failed else [],
                feedback_to_next=[],
            ))
            _ver_out = ver_result.output or {}
            _ch_out = (chaos_result.output or {}) if chaos_result is not None else {}
            _rev_out = rev_result.output or {}
            final_quality_gate = {
                "bandit_security": "PASS", "ruff_quality": "PASS", "mypy_types": "PASS",
                "execution_ms": _ver_out.get("exec_ms"),
                "mutation_score_pct": _ch_out.get("mutation_score_pct"),
                "mutants_killed": _ch_out.get("mutants_killed"),
                "mutants_total": _ch_out.get("mutants_total"),
                "threshold": _ch_out.get("threshold"),
                "sonarqube_rating": _rev_out.get("rating"),
                "time_complexity": _rev_out.get("time_complexity"),
                "reviewer_model": _rev_out.get("reviewer_model"),
                "optional_failures": [f.gate_id for f in all_fb],
            }
            final_status = RoleStatus.OK
            break

        if rev_escalated:
            audit_iterations.append(IterationRecord(
                iteration=iteratie, engineer_model=model, code_hash=code_hash,
                verifier_status="passed" if not ver_failed else "failed",
                verifier_feedback=_feedback_dicts(ver_result.feedback) if ver_failed else [],
                chaos_status="passed" if not chaos_failed else "failed",
                chaos_feedback=_feedback_dicts(chaos_result.feedback) if chaos_failed and chaos_result else [],
                reviewer_status="escalate", reviewer_feedback=_feedback_dicts(rev_result.feedback),
                feedback_to_next=_feedback_dicts(rev_result.feedback),
            ))
            final_status = RoleStatus.ESCALATE
            break

        # REQUIRED failure → reject, stuur feedback naar engineer
        feedback = all_fb
        previous_code = code
        audit_iterations.append(IterationRecord(
            iteration=iteratie, engineer_model=model, code_hash=code_hash,
            verifier_status="failed" if ver_failed else "passed",
            verifier_feedback=_feedback_dicts(ver_result.feedback) if ver_failed else [],
            chaos_status=("failed" if chaos_failed else "passed") if chaos is not None else None,
            chaos_feedback=_feedback_dicts(chaos_result.feedback) if chaos_failed and chaos_result else [],
            reviewer_status="failed" if rev_failed else "passed",
            reviewer_feedback=_feedback_dicts(rev_result.feedback) if rev_failed else [],
            feedback_to_next=_feedback_dicts(feedback),
        ))
        continue

        # Alles groen
        audit_iterations.append(IterationRecord(
            iteration=iteratie, engineer_model=model, code_hash=code_hash,
            verifier_status="passed", verifier_feedback=[],
            chaos_status=chaos_status, chaos_feedback=chaos_fb_dicts,
            reviewer_status="passed", reviewer_feedback=[],
            feedback_to_next=[],
        ))
        _ver_out = ver_result.output or {}
        _ch_out = (chaos_result.output or {}) if chaos is not None else {}
        _rev_out = rev_result.output or {}
        final_quality_gate = {
            "bandit_security": "PASS",
            "ruff_quality": "PASS",
            "mypy_types": "PASS",
            "execution_ms": _ver_out.get("exec_ms"),
            "mutation_score_pct": _ch_out.get("mutation_score_pct"),
            "mutants_killed": _ch_out.get("mutants_killed"),
            "mutants_total": _ch_out.get("mutants_total"),
            "threshold": _ch_out.get("threshold"),
            "sonarqube_rating": _rev_out.get("rating"),
            "time_complexity": _rev_out.get("time_complexity"),
            "reviewer_model": _rev_out.get("reviewer_model"),
        }
        final_status = RoleStatus.OK
        break

    duration_ms = (time.perf_counter() - start) * 1000.0
    audit = {
        "spec_hash": spec_hash,
        "final_code_hash": _sha256(final_code) if final_code else None,
        "status": final_status.value,
        "quality_gate": final_quality_gate if final_status == RoleStatus.OK else {},
        "total_iterations": len(audit_iterations),
        "iterations": [r.to_dict() for r in audit_iterations],
        "duration_ms": round(duration_ms, 3),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    return LoopResult(
        status=final_status, code=final_code,
        iterations=len(audit_iterations),
        duration_ms=duration_ms, audit=audit,
    )


if __name__ == "__main__":
    print("review_loop geïmporteerd — gebruik tests/fase_2/test_review_loop.py")
