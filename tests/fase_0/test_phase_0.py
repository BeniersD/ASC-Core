"""
Fase-0 acceptatietest.
Gebruik: python -m tests.fase_0.test_phase_0
"""
from __future__ import annotations

import sys
from dataclasses import FrozenInstanceError

from factory.spec_schema import SpecValidationError, validate_spec
from factory.quality_policy import POLICIES, check_against_policy, get_policy
from factory.gate_contract import (
    GATES, GATE_MATRIX, required_gates, GateStatus, verdict_for_tier, GateResult,
)


def test_grondwet_heeft_negen_regels() -> None:
    with open("CONSTITUTION.md", "r", encoding="utf-8") as f:
        inhoud = f.read()
    aantal = sum(1 for line in inhoud.splitlines() if line.startswith("## Regel"))
    assert aantal == 9, f"Verwacht 9 regels, gevonden {aantal}"


def _geldige_spec() -> dict:
    return {
        "task_id": "issue_999", "version": "1.0", "criticality_tier": "S2",
        "function_name": "test_functie",
        "goal": "Dit is een voldoende lange goal voor de test.",
        "constraints": ["eis 1"],
        "verification_assertions": [
            "assert test_functie(1) == 1", "assert test_functie(2) == 2",
            "assert test_functie(0) == 0", "assert test_functie(-1) == -1",
        ],
        "z3_formal_check": None,
    }


def test_schema_accepteert_geldige_spec() -> None:
    spec = validate_spec(_geldige_spec())
    assert spec.task_id == "issue_999"


def test_schema_rejecteert_te_weinig_assertions() -> None:
    raw = _geldige_spec()
    raw["verification_assertions"] = ["assert True"]
    try:
        validate_spec(raw)
    except SpecValidationError as e:
        assert "verification_assertions" in str(e)
        return
    raise AssertionError("Te weinig assertions werd geaccepteerd")


def test_schema_rejecteert_assert_zonder_prefix() -> None:
    raw = _geldige_spec()
    raw["verification_assertions"][0] = "test_functie(1) == 1"
    try:
        validate_spec(raw)
    except SpecValidationError as e:
        assert "assert" in str(e)
        return
    raise AssertionError("Assertie zonder prefix werd geaccepteerd")


def test_schema_rejecteert_s0_zonder_z3() -> None:
    raw = _geldige_spec()
    raw["criticality_tier"] = "S0"
    try:
        validate_spec(raw)
    except SpecValidationError as e:
        assert "z3" in str(e).lower()
        return
    raise AssertionError("S0 zonder Z3 werd geaccepteerd")


def test_schema_accepteert_s0_met_z3() -> None:
    raw = _geldige_spec()
    raw["criticality_tier"] = "S0"
    raw["z3_formal_check"] = {
        "description": "x moet positief zijn",
        "z3_python_script": "import z3\nx = z3.Real('x')\ns = z3.Solver()\ns.add(x > 0)\nassert s.check() == z3.sat",
    }
    spec = validate_spec(raw)
    assert spec.criticality_tier == "S0"
    assert spec.z3_formal_check is not None


def test_policy_is_immutabel() -> None:
    p = get_policy("S0")
    try:
        p.min_mutation_score_pct = 10.0  # type: ignore[misc]
    except FrozenInstanceError:
        return
    raise AssertionError("QualityPolicy is niet immutabel")


def test_policy_drempels_zijn_strikt_gesorteerd() -> None:
    s0, s1, s2, s3 = (POLICIES[t].min_mutation_score_pct for t in ("S0", "S1", "S2", "S3"))
    assert s0 > s1 > s2 > s3


def test_policy_rejecteert_lage_mutation() -> None:
    verdict = check_against_policy(
        "S0", mutation_score_pct=0.0, time_complexity="O(1)",
        execution_ms=1.0, has_z3_proof=True, sonarqube_rating="A",
    )
    assert not verdict.ok
    assert any("mutation" in f for f in verdict.failures)


def test_policy_accepteert_perfecte_s0() -> None:
    verdict = check_against_policy(
        "S0", mutation_score_pct=95.0, time_complexity="O(n)",
        execution_ms=10.0, has_z3_proof=True, sonarqube_rating="A",
    )
    assert verdict.ok, verdict.failures


def test_contract_heeft_twaalf_gates() -> None:
    assert len(GATES) == 12


def test_contract_provenance_altijd_verplicht() -> None:
    for tier in ("S0", "S1", "S2", "S3"):
        assert GATE_MATRIX[tier]["G10"] == GateStatus.REQUIRED


def test_contract_verdict_blokkeert_bij_required_failure() -> None:
    results = [GateResult(f"G{i}", True, "") for i in range(12)]
    results[9] = GateResult("G9", False, "score 0%")
    ok, failures = verdict_for_tier("S0", results)
    assert not ok
    assert any("G9" in f for f in failures)


def test_contract_s2_mag_g11_falen() -> None:
    results = [GateResult(gid, True, "") for gid in
        ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7", "G9", "G10")]
    results.append(GateResult("G11", False, "review B"))
    ok, failures = verdict_for_tier("S2", results)
    assert ok, failures


def main() -> int:
    tests = [(name, fn) for name, fn in globals().items()
             if name.startswith("test_") and callable(fn)]
    gefaald = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except AssertionError as e:
            print(f"FAIL  {name}: {e}")
            gefaald += 1
    print(f"\n{len(tests) - gefaald}/{len(tests)} tests geslaagd")
    return 0 if gefaald == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
