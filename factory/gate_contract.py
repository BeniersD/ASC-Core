"""
ASC-Core — Gate-contract per tier
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from factory.spec_schema import TIERS


class GateStatus(str, Enum):
    REQUIRED = "required"
    OPTIONAL = "optional"
    NOT_APPLICABLE = "n/a"


@dataclass(frozen=True)
class Gate:
    id: str
    name: str
    description: str


GATES: tuple[Gate, ...] = (
    Gate("G0",  "Schema",      "Spec voldoet aan factory.spec_schema.Spec"),
    Gate("G1",  "Syntax",      "Code parseert als geldige Python"),
    Gate("G2",  "Sandbox",     "Code draait in een subprocess zonder netwerk"),
    Gate("G3",  "Security",    "Bandit vindt geen issues; geen verboden imports"),
    Gate("G4",  "Types",       "Mypy strict slaagt"),
    Gate("G5",  "Quality",     "Ruff slaagt; cyclomatic complexity <= drempel"),
    Gate("G6",  "Performance", "Big-O en exec_ms binnen policy"),
    Gate("G7",  "Correctness", "Alle verification_assertions slagen"),
    Gate("G8",  "Formal",      "Z3-bewijs levert UNSAT (S0/S1 verplicht)"),
    Gate("G9",  "Mutation",    "Chaos-QA score haalt tier-drempel"),
    Gate("G10", "Provenance",  "record_hash is reproduceerbaar"),
    Gate("G11", "Review",      "AI-review geeft rating >= policy-minimum"),
)

GATE_INDEX: dict[str, Gate] = {g.id: g for g in GATES}
assert len(GATE_INDEX) == len(GATES)


GATE_MATRIX: dict[str, dict[str, GateStatus]] = {
    "S0": {g.id: GateStatus.REQUIRED for g in GATES},
    "S1": {**{g.id: GateStatus.REQUIRED for g in GATES}, "G8": GateStatus.OPTIONAL},
    "S2": {**{g.id: GateStatus.REQUIRED for g in GATES}, "G8": GateStatus.NOT_APPLICABLE, "G11": GateStatus.OPTIONAL},
    "S3": {
        "G0": GateStatus.REQUIRED, "G1": GateStatus.REQUIRED, "G2": GateStatus.REQUIRED,
        "G3": GateStatus.REQUIRED, "G4": GateStatus.OPTIONAL, "G5": GateStatus.OPTIONAL,
        "G6": GateStatus.OPTIONAL, "G7": GateStatus.REQUIRED, "G8": GateStatus.NOT_APPLICABLE,
        "G9": GateStatus.OPTIONAL, "G10": GateStatus.REQUIRED, "G11": GateStatus.NOT_APPLICABLE,
    },
}

for tier in TIERS:
    assert tier in GATE_MATRIX
    assert set(GATE_MATRIX[tier].keys()) == set(GATE_INDEX.keys())
    assert GATE_MATRIX[tier]["G10"] == GateStatus.REQUIRED


def gates_for(tier: str) -> dict[str, GateStatus]:
    if tier not in GATE_MATRIX:
        raise ValueError(f"Onbekende tier: '{tier}'")
    return dict(GATE_MATRIX[tier])


def required_gates(tier: str) -> tuple[str, ...]:
    return tuple(gid for gid, s in GATE_MATRIX[tier].items() if s == GateStatus.REQUIRED)


@dataclass(frozen=True)
class GateResult:
    gate_id: str
    passed: bool
    detail: str


def verdict_for_tier(tier: str, results: list[GateResult]) -> tuple[bool, list[str]]:
    matrix = GATE_MATRIX[tier]
    by_id = {r.gate_id: r for r in results}
    failures: list[str] = []
    for gate in GATES:
        status = matrix[gate.id]
        if status == GateStatus.NOT_APPLICABLE:
            continue
        result = by_id.get(gate.id)
        if result is None:
            if status == GateStatus.REQUIRED:
                failures.append(f"{gate.id}: niet uitgevoerd")
            continue
        if not result.passed and status == GateStatus.REQUIRED:
            failures.append(f"{gate.id}: {result.detail}")
    return (len(failures) == 0, failures)


if __name__ == "__main__":
    print(f"Gates: {len(GATES)}")
    for tier in TIERS:
        req = required_gates(tier)
        print(f"{tier}: {len(req)} verplicht -> {', '.join(req)}")
