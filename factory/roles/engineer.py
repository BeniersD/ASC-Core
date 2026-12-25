"""
ASC-Core — Engineer Role (Regel 1, 9)

Genereert Python-code uit een spec. Ontvangt optioneel rijke feedback
van de vorige iteratie en verwerkt die in de prompt.
"""
from __future__ import annotations

import glob
import json
import os

from factory.ai_router import vraag_ai_met_failover
from factory.roles.base import Feedback, Role, RoleResult, RoleStatus


class EngineerRole(Role):
    name = "engineer"
    tier = 3
    description = "Genereert Python-code uit spec + optionele feedback"

    def can_handle(self, task: dict) -> bool:
        spec = task.get("spec")
        if not isinstance(spec, dict):
            return False
        return "function_name" in spec and "goal" in spec

    def execute(self, task: dict) -> RoleResult:
        spec = task["spec"]
        feedback: list[Feedback] = task.get("feedback", [])
        previous_code: str | None = task.get("previous_code")

        prompt = self._build_prompt(spec, feedback, previous_code)
        prefer = task.get("prefer_provider") or None
        try:
            code, model_id = vraag_ai_met_failover(
                prompt, voorkeur_shufflen=True, prefer=prefer,
            )
            code = self._clean_code(code)
            provider = model_id.split("/", 1)[0] if "/" in model_id else model_id
            return RoleResult(
                status=RoleStatus.OK,
                output={"code": code, "provider": provider, "model": model_id},
            )
        except Exception as e:
            return RoleResult(
                status=RoleStatus.FAILED,
                feedback=[Feedback(
                    gate_id="engineer",
                    reason="LLM-generatie faalde",
                    detail=str(e),
                    severity="error",
                )],
            )

    def _clean_code(self, code: str) -> str:
        code = code.strip()
        if code.startswith("```"):
            lines = code.splitlines()
            if len(lines) >= 2 and lines[-1].startswith("```"):
                code = "\n".join(lines[1:-1])
            else:
                code = "\n".join(lines[1:])
        return code.strip()

    def _build_prompt(
        self,
        spec: dict,
        feedback: list[Feedback],
        previous_code: str | None,
    ) -> str:
        existing = self._existing_modules()
        lines = [
            "Je bent een Principal Software Engineer zonder systeemrechten.",
            "Genereer UITSLUITEND schone, veilige, volledig getypeerde Python-code.",
            "Geen markdown, geen uitleg, geen eigen prints of tests.",
            "GEEN assert-statements in de code — de assertions staan in de spec en worden",
            "door de verifier in een aparte sandbox uitgevoerd, NIET in jouw module.",
            "",
            "=== TYPE-HINTS (verplicht, mypy strict) ===",
            "Elke parameter en retourwaarde heeft een type-hint.",
            "Gebruik lowercase: list[float], dict[str, float], tuple[float, float], set[int].",
            "GEEN List[], Dict[], Optional[], Union[], Tuple[] — die falen op mypy strict.",
            "Voorbeelden:",
            "  def f(x: float, y: list[float]) -> dict[str, float]: ...",
            "  def g(items: list[int], flag: bool) -> int: ...",
            "",
            "=== COMPLEXITY (verplicht, ruff C901 < 10) ===",
            "Houd elke functie onder 10 cyclomatic complexity.",
            "Geen geneste if/for (max 2 niveaus diep).",
            "Gebruik hulpfuncties voor complexe logica.",
            "",
            "=== IMPORTS (verplicht, ruff F401/F841) ===",
            "Importeer alleen wat je gebruikt.",
            "Geen ongebruikte variabelen.",
            "",
            "=== SPECIFICATIE ===",
            json.dumps(spec, indent=2, ensure_ascii=False),
            "",
            f"Beschikbare bedrijfsmodules:\n{existing}",
            "",
            "Eis: Schrijf algoritmisch optimale code. Vermijd security-risico's.",
        ]
        if previous_code:
            lines += ["", "Je vorige code:", previous_code]
        if feedback:
            lines += [
                "",
                "=== FEEDBACK OP VORIGE POGING ===",
                "\n\n".join(f.as_prompt() for f in feedback),
                "",
                "Los elk punt op. Behoud wat goed werkte.",
                "Bij mypy-fouten: voeg exacte type-hints toe op de genoemde regels.",
                "Bij ruff C901: splits de functie in hulpfuncties.",
                "Bij ruff F401/F841: verwijder ongebruikte imports/variabelen.",
            ]
        return "\n".join(lines)

    def _existing_modules(self) -> str:
        try:
            entries = []
            for path in sorted(glob.glob("specs/*.json")):
                with open(path, "r", encoding="utf-8") as f:
                    s = json.load(f)
                fn = s.get("function_name")
                if fn and os.path.exists(f"src/{fn}.py"):
                    entries.append(f"- from src.{fn} import {fn}")
            return "\n".join(entries) if entries else "Geen eerdere modules beschikbaar."
        except Exception:
            return "Geen eerdere modules beschikbaar."
