"""
ASC-Core — Spec Refiner Role (Regel 1, 9)
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from factory.ai_providers.config import TaskType
from factory.ai_router import vraag_ai_met_failover
from factory.roles.base import Feedback, Role, RoleResult, RoleStatus
from factory.roles.chaos_qa import run_mutation_analysis
from factory.sandbox_executor import run_in_sandbox


class SpecRefinerRole(Role):
    name = "spec_refiner"
    tier = 2
    description = "Verbetert assertions op basis van chaos-feedback"

    def can_handle(self, task: dict) -> bool:
        return (
            isinstance(task.get("spec"), dict)
            and isinstance(task.get("feedback"), list)
            and isinstance(task.get("existing_code"), str)
            and bool(task["existing_code"].strip())
        )

    def execute(self, task: dict) -> RoleResult:
        spec = task["spec"]
        feedback = task["feedback"]
        existing_code = task["existing_code"]
        exclude = set(task.get("exclude_providers", []))

        old_assertions = spec.get("verification_assertions", [])
        old_score, old_killed, old_total = run_mutation_analysis(existing_code, old_assertions)

        prompt = self._build_prompt(spec, feedback, existing_code, old_assertions)
        try:
            response, model = vraag_ai_met_failover(
                prompt, task_type=TaskType.MATH_REASONING, exclude_providers=exclude,
            )
        except Exception as e:
            return RoleResult(
                status=RoleStatus.ESCALATE,
                feedback=[Feedback(gate_id="spec_refiner", reason="AI-call faalde", detail=str(e)[:200])],
            )

        new_assertions = self._parse_assertions(response)
        print(f"[SpecRefiner] Voorgestelde assertions ({len(new_assertions)}):")
        for a in new_assertions:
            print(f"  {a}")

        if not new_assertions:
            return RoleResult(
                status=RoleStatus.ESCALATE,
                feedback=[Feedback(gate_id="spec_refiner", reason="geen assertions geparsed", detail=response[:200])],
            )

        new_assertions = [a if a.startswith("assert ") else "assert " + a for a in new_assertions]

        invalid = []
        for a in new_assertions:
            r = run_in_sandbox(existing_code, [a], timeout_seconds=5.0)
            if not r.passed:
                invalid.append({"assertion": a[:80], "error": r.error_detail[:100]})

        if invalid:
            return RoleResult(
                status=RoleStatus.FAILED,
                output={"invalid_assertions": invalid, "old_score": old_score},
                feedback=[Feedback(
                    gate_id="spec_refiner",
                    reason=f"{len(invalid)} assertions falen op bestaande code",
                    detail=str(invalid[:3]),
                    suggestion="Genereer assertions die op de HUIDIGE code slagen.",
                )],
            )
            
        # Validatie: alle oude assertions moeten nog in de nieuwe set zitten
        missing_old = [a for a in old_assertions if a not in new_assertions]
        if missing_old:
            new_assertions = old_assertions + new_assertions
            new_assertions = list(dict.fromkeys(new_assertions))
        new_score, new_killed, new_total = run_mutation_analysis(existing_code, new_assertions)
        
        if new_score <= old_score:
            return RoleResult(
                status=RoleStatus.FAILED,
                output={"old_score": old_score, "new_score": new_score,
                        "old_killed": f"{old_killed}/{old_total}",
                        "new_killed": f"{new_killed}/{new_total}"},
                feedback=[Feedback(
                    gate_id="spec_refiner",
                    reason=f"geen verbetering: {old_score}% -> {new_score}%",
                    detail=f"old {old_killed}/{old_total}, new {new_killed}/{new_total}",
                    suggestion="Voeg assertions toe die specifiek de survivor-hints dekken.",
                )],
            )

        # Behoud oude assertions, voeg nieuwe toe (dedupe)
        combined = list(dict.fromkeys(old_assertions + new_assertions))
        new_spec = dict(spec)
        combined = list(dict.fromkeys(old_assertions + new_assertions))
        new_spec["verification_assertions"] = combined

        return RoleResult(
            status=RoleStatus.OK,
            output={
                "spec": new_spec,
                "old_score": old_score, "new_score": new_score,
                "old_killed": f"{old_killed}/{old_total}",
                "new_killed": f"{new_killed}/{new_total}",
                "assertions_added": len(new_assertions) - len(old_assertions),
                "refiner_model": model,
                "refined_at": datetime.now(timezone.utc).isoformat(),
            },
        )

    def _build_prompt(self, spec, feedback, existing_code, old_assertions) -> str:
        survivors = []
        for fb in feedback:
            if fb.get("gate") == "G9":
                detail = fb.get("detail", "")
                if "Overlevenden:" in detail:
                    hints_str = detail.split("Overlevenden:", 1)[1].strip()
                    survivors = [h.strip() for h in hints_str.split(";") if h.strip()]
                elif detail:
                    survivors = [detail]

        survivors_block = ""
        if survivors:
            survivors_block = "OVERLEVENDE MUTANTEN:\n"
            for j, s in enumerate(survivors, 1):
                survivors_block += f"  {j}. {s}\n"

        return (
            "Je bent een Senior Test Engineer. Een module faalt op mutation testing.\n\n"
            f"Specificatie: {json.dumps(spec, indent=2, ensure_ascii=False)}\n\n"
            "Huidige assertions:\n"
            + "\n".join("- " + a for a in old_assertions)
            + "\n\nBestaande GOEDGEKEURDE code:\n"
            + existing_code
            + "\n\n" + survivors_block
            + "\nGenereer 2 tot 4 NIEUWE assertions die:\n"
            "1. Specifiek de OVERLEVENDE mutanten doden\n"
            "2. GEGARANDEERD SLAGEN op de bestaande code\n"
            "3. Beginnen met 'assert '\n\n"
            "Geef UITSLUITEND geldige JSON:\n"
            '{"assertions": ["assert bereken_btw(0) == 0.0"]}\n'
        )

    def _parse_assertions(self, raw: str) -> list[str]:
        lines = raw.strip().splitlines()
        while lines and lines[0].strip().startswith("`"):
            lines.pop(0)
        while lines and lines[-1].strip().startswith("`"):
            lines.pop()
        cleaned = "\n".join(lines).strip()
        try:
            data = json.loads(cleaned, strict=False)
            if isinstance(data, dict) and isinstance(data.get("assertions"), list):
                return [str(a).strip() for a in data["assertions"] if isinstance(a, str) and a.strip()]
            if isinstance(data, list):
                return [str(a).strip() for a in data if isinstance(a, str) and a.strip()]
        except json.JSONDecodeError:
            pass
        return []


def _cli():
    from factory.spec_schema import validate_file
    from factory.roles.verifier import VerifierRole
    from factory.roles.chaos_qa import ChaosQARole

    if len(sys.argv) < 2:
        print("Gebruik: python -m factory.roles.spec_refiner <spec_path> [--dry]")
        sys.exit(2)

    spec_path = sys.argv[1]
    dry = "--dry" in sys.argv
    spec = validate_file(spec_path)
    code_path = f"src/{spec.function_name}.py"
    if not Path(code_path).exists():
        print(f"Code niet gevonden: {code_path}")
        sys.exit(1)
    code = Path(code_path).read_text()

    spec_dict = {
        "task_id": spec.task_id, "version": spec.version,
        "criticality_tier": spec.criticality_tier,
        "function_name": spec.function_name, "goal": spec.goal,
        "constraints": list(spec.constraints),
        "verification_assertions": list(spec.verification_assertions),
    }

    ver = VerifierRole().execute({"spec": spec_dict, "code": code})
    if not ver.ok:
        print(f"Code faalt verifier ({[f.gate_id for f in ver.feedback]})")
        sys.exit(1)

    chaos = ChaosQARole().execute({"spec": spec_dict, "code": code})
    print(f"Chaos: {chaos.output['mutation_score_pct']}% ({chaos.output['mutants_killed']}/{chaos.output['mutants_total']})")
    if chaos.ok:
        print("Chaos slaagt al")
        sys.exit(0)

    fb = [{"gate": f.gate_id, "reason": f.reason, "detail": f.detail} for f in chaos.feedback]
    result = SpecRefinerRole().execute({"spec": spec_dict, "feedback": fb, "existing_code": code})

    if not result.ok:
        print(f"X Refine faalde: {[f.reason for f in result.feedback]}")
        sys.exit(1)

    out = result.output
    print(f"\nOK Refined: {out['old_score']}% -> {out['new_score']}%")
    print(f"  Nieuwe assertions: {out['assertions_added']}")
    print(f"  Model: {out['refiner_model']}")

    if not dry:
        Path("specs/archive").mkdir(exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = Path("specs/archive") / f"{spec.task_id}_{ts}_pre_refine.json"
        backup.write_text(Path(spec_path).read_text())
        Path(spec_path).write_text(json.dumps(out["spec"], indent=2, ensure_ascii=False))
        print(f"  Backup: {backup}")


if __name__ == "__main__":
    _cli()
