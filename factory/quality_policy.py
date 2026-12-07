"""
ASC-Core — Kwaliteitsbeleid per tier (immutabel)
"""
from __future__ import annotations

from dataclasses import dataclass

from factory.spec_schema import TIERS

_BIG_O_ORDER = ("O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(n³)")


def big_o_rank(notation: str) -> int:
    normalized = notation.strip()
    aliases = {
        "O(n^2)": "O(n²)", "O(n2)": "O(n²)",
        "O(n^3)": "O(n³)", "O(n3)": "O(n³)",
        "O(nlogn)": "O(n log n)",
    }
    normalized = aliases.get(normalized, normalized)
    if normalized not in _BIG_O_ORDER:
        raise ValueError(f"Onbekende Big-O notatie: '{notation}'")
    return _BIG_O_ORDER.index(normalized)


@dataclass(frozen=True)
class QualityPolicy:
    tier: str
    min_mutation_score_pct: float
    max_big_o: str
    max_execution_ms: float
    z3_required: bool
    min_sonarqube_rating: str


POLICIES: dict[str, QualityPolicy] = {
    "S0": QualityPolicy("S0", 90.0, "O(n log n)",  50.0, True,  "A"),
    "S1": QualityPolicy("S1", 80.0, "O(n)",        100.0, True,  "A"),
    "S2": QualityPolicy("S2", 70.0, "O(n²)",       200.0, False, "A"),
    "S3": QualityPolicy("S3", 50.0, "O(n³)",       500.0, False, "B"),
}

assert set(POLICIES.keys()) == set(TIERS)


def get_policy(tier: str) -> QualityPolicy:
    if tier not in POLICIES:
        raise ValueError(f"Onbekende tier: '{tier}'")
    return POLICIES[tier]


@dataclass(frozen=True)
class PolicyVerdict:
    ok: bool
    failures: tuple[str, ...]


def check_against_policy(
    tier: str,
    *,
    mutation_score_pct: float | None,
    time_complexity: str | None,
    execution_ms: float | None,
    has_z3_proof: bool,
    sonarqube_rating: str,
) -> PolicyVerdict:
    policy = get_policy(tier)
    failures: list[str] = []

    if mutation_score_pct is None:
        failures.append("mutation_score_pct ontbreekt")
    elif mutation_score_pct < policy.min_mutation_score_pct:
        failures.append(f"mutation {mutation_score_pct}% < {policy.min_mutation_score_pct}%")

    if time_complexity is None:
        failures.append("time_complexity ontbreekt")
    else:
        try:
            if big_o_rank(time_complexity) > big_o_rank(policy.max_big_o):
                failures.append(f"big-O {time_complexity} > {policy.max_big_o}")
        except ValueError as e:
            failures.append(str(e))

    if execution_ms is None:
        failures.append("execution_ms ontbreekt")
    elif execution_ms > policy.max_execution_ms:
        failures.append(f"exec_ms {execution_ms} > {policy.max_execution_ms}")

    if policy.z3_required and not has_z3_proof:
        failures.append(f"tier {tier} vereist Z3")

    rating_order = {"A": 0, "B": 1, "C": 2, "D": 3}
    if sonarqube_rating not in rating_order:
        failures.append(f"onbekende rating '{sonarqube_rating}'")
    elif rating_order[sonarqube_rating] > rating_order[policy.min_sonarqube_rating]:
        failures.append(f"rating {sonarqube_rating} < vereist {policy.min_sonarqube_rating}")

    return PolicyVerdict(ok=not failures, failures=tuple(failures))


if __name__ == "__main__":
    for tier, p in POLICIES.items():
        z3 = "verplicht" if p.z3_required else "optioneel"
        print(f"{tier}: mutation>={p.min_mutation_score_pct}%  big-O<={p.max_big_o}  exec<={p.max_execution_ms}ms  Z3={z3}  rating>={p.min_sonarqube_rating}")
