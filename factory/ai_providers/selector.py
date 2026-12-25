"""
ASC-Core — Provider/model-selectie

Kiest op basis van:
- Task-type geschiktheid
- Reputatie (succes-rate)
- Latency-klasse
- Rate-limit headroom
- JSON-mode (voor SPEC_PARSING)

Weighted score = 0.35*reputation + 0.2*latency + 0.2*headroom + 0.1*json_bonus + 0.15*tier_bonus
"""
from __future__ import annotations

from dataclasses import dataclass

from factory.ai_providers.config import (
    PROVIDERS, ProviderSpec, TaskType, latency_score,
)
from factory.ai_providers.telemetry import telemetry


_JSON_TASKS = {TaskType.SPEC_PARSING}


@dataclass(frozen=True)
class Candidate:
    provider: str
    spec: ProviderSpec
    models: tuple[str, ...]
    score: float


def _tier_bonus(provider: ProviderSpec) -> float:
    return {"free": 1.0, "free_tier": 1.0, "paid": 0.4}.get(provider.tier, 0.5)


def select_candidates(
    task_type: TaskType,
    exclude: set[str] | None = None,
    prefer: str | None = None,
    require_gdpr_safe: bool = False,
    require_json_mode: bool = False,
) -> list[Candidate]:
    """Retourneert gesorteerde kandidaten (hoogste score eerst)."""
    exclude = exclude or set()
    candidates: list[Candidate] = []

    for name, spec in PROVIDERS.items():
        if name in exclude:
            continue
        if require_free_tier() and spec.tier == "paid":
            continue
        if require_gdpr_safe and not spec.gdpr_safe:
            continue
        if require_json_mode and not spec.supports_json_mode:
            continue
        if telemetry.in_cooldown(name):
            continue

        models = spec.models_for(task_type)
        if not models:
            continue
        

        rep = telemetry.score(name, task_type.value)
        lat = latency_score(spec)
        headroom = telemetry.rate_headroom(name, spec)
        json_bonus = 1.0 if (spec.supports_json_mode and task_type in _JSON_TASKS) else 0.5
        tier_b = _tier_bonus(spec)

        score = (
            0.35 * rep
            + 0.20 * lat
            + 0.20 * headroom
            + 0.10 * json_bonus
            + 0.15 * tier_b
        )
        if prefer and name == prefer:
            score += 1.0

        candidates.append(Candidate(provider=name, spec=spec, models=models, score=score))

    candidates.sort(key=lambda c: c.score, reverse=True)
    return candidates


def require_free_tier() -> bool:
    import os
    return os.environ.get("ASC_FREE_TIER_ONLY", "0") == "1"

