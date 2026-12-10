"""
ASC-Core — Reviewer Role (Regel 1, 9)

Beoordeelt code op kwaliteit die statische gates niet vangen:
Big-O-optimaliteit, algoritmische keuzes, edge cases.

Gebruikt een ANDER model dan de Engineer (Regel 1: geen zelfbeoordeling).
"""
from __future__ import annotations

import json
import re

from factory.ai_router import vraag_ai_met_failover
from factory.roles.base import Feedback, Role, RoleResult, RoleStatus


class ReviewerRole(Role):
    name = "reviewer"
    tier = 3
    description = "Rating A/B/C/D + Big-O advies, met een ander model dan Engineer"

    def can_handle(self, task: dict) -> bool:
        spec = task.get("spec")
        code = task.get("code")
        return isinstance(spec, dict) and isinstance(code, str) and bool(code.strip())

    def execute(self, task: dict) -> RoleResult:
        spec = task["spec"]
        code = task["code"]
        engineer_provider = task.get("engineer_provider", "")
        exec_ms = task.get("exec_ms")

        prompt = self._build_prompt(spec, code, exec_ms)
        exclude = {engineer_provider} if engineer_provider else set()

        try:
            response, model_id = vraag_ai_met_failover(
                prompt, voorkeur_shufflen=True, exclude_providers=exclude,
            )
        except Exception as e:
            return RoleResult(
                status=RoleStatus.ESCALATE,
                feedback=[Feedback(
                    gate_id="G11", reason="geen reviewer-model beschikbaar",
                    detail=str(e),
                    suggestion="Controleer of minstens twee providers bereikbaar zijn.",
                )],
            )

        review = self._parse_json(response)
        if review is None:
            return RoleResult(
                status=RoleStatus.ESCALATE,
                feedback=[Feedback(
                    gate_id="G11", reason="reviewer-response onparseerbaar",
                    detail=response[:300],
                    suggestion="Reviewer moet geldige JSON teruggeven.",
                )],
            )

        rating = review.get("rating", "B")
        is_optimal = bool(review.get("is_optimal", True))
        advice = review.get("optimization_advice", "")
        metadata = {
            "rating": rating, "is_optimal": is_optimal,
            "reviewer_model": model_id, "advice": advice,
        }

        if is_optimal and rating == "A":
            return RoleResult(status=RoleStatus.OK, output=metadata)

        return RoleResult(
            status=RoleStatus.FAILED, output=metadata,
            feedback=[Feedback(
                gate_id="G11",
                reason=f"rating {rating}, optimal={is_optimal}",
                detail=advice[:300],
                suggestion=advice[:300] or "Herschrijf met efficiënter algoritme.",
            )],
        )

    def _build_prompt(self, spec: dict, code: str, exec_ms: float | None) -> str:
        exec_str = f"{exec_ms:.2f}ms" if isinstance(exec_ms, (int, float)) else "onbekend"
        return f"""Je bent een Principal Code Reviewer. Beoordeel deze Python-functie op kwaliteit die statische tools niet kunnen vangen: Big-O-optimaliteit, algoritmische keuzes, edge cases, idioom.

Specificatie: {spec.get('goal', '')}
Gemeten uitvoeringstijd: {exec_str}

Code:
{code}

Geef UITSLUITEND geldige JSON terug (geen markdown):
{{
  "rating": "A",
  "is_optimal": true,
  "time_complexity": "O(1)",
  "optimization_advice": "Geen optimalisatie nodig."
}}

Zet "is_optimal" alleen op false als het algoritme aantoonbaar inefficiënter is dan nodig (bijv. O(n^2) terwijl O(n) via dict/set kan)."""

    def _parse_json(self, raw: str) -> dict | None:
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
        try:
            data = json.loads(raw, strict=False)
            return data if isinstance(data, dict) else None
        except json.JSONDecodeError:
            pass
        # Reparatie-poging: zoek eerste { ... } blok
        start = raw.find("{")
        end = raw.rfind("}")
        if start >= 0 and end > start:
            try:
                data = json.loads(raw[start:end+1], strict=False)
                return data if isinstance(data, dict) else None
            except json.JSONDecodeError:
                pass
        return None
