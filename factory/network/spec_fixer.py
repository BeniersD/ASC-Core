"""
ASC-Core — Spec Fixer (mechanisch + AI)
Repareert G0-fails met minimale AI-calls.
"""
from __future__ import annotations

import glob
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from factory.ai_providers.config import TaskType
from factory.ai_router import vraag_ai_met_failover
from factory.sandbox_executor import run_in_sandbox
from factory.spec_schema import SpecValidationError, validate_spec


def _mechanical(raw: dict) -> dict:
    """Gratis fixes zonder AI."""
    r = json.loads(json.dumps(raw))
    if "criticality_tier" not in r or r["criticality_tier"] not in ("S0", "S1", "S2", "S3"):
        r["criticality_tier"] = "S2"
    # Strip try-blokken met alleen asserts
    new_asserts = []
    for a in r.get("verification_assertions", []):
        s = a.strip() if isinstance(a, str) else ""
        if s.startswith("try:"):
            # Extract asserts uit try-blok
            inner = re.findall(r"^\s+(assert .+)$", a, flags=re.MULTILINE)
            new_asserts.extend(inner)
        else:
            new_asserts.append(a)
    r["verification_assertions"] = new_asserts
    return r


def _ai_fix_assertions(raw: dict, existing_code: str | None) -> list[str] | None:
    """Vraagt de AI om betere assertions. Retourneert None bij falen."""
    current = raw.get("verification_assertions", [])
    goal = raw.get("goal", "")
    fn_name = raw.get("function_name", "")

    code_block = ""
    if existing_code:
        code_block = f"\n\nBestaande code (moet blijven werken):\n```python\n{existing_code}\n```"

    prompt = (
        f"Je bent een Senior Test Engineer. Herschrijf assertions voor deze functie.\n\n"
        f"Functie: {fn_name}\nDoel: {goal}\n\n"
        f"Huidige assertions (mogelijk zwak):\n"
        + "\n".join(f"- {a}" for a in current)
        + code_block
        + "\n\nGenereer 5-6 ROBUUSTE assertions die:\n"
        "1. De kernfunctionaliteit testen\n"
        "2. Randgevallen dekken (0, negatief, leeg, grensgeval)\n"
        "3. Beginnen met 'assert '\n"
        "4. ÉÉN expressie per assertion (geen 'result = ...')\n"
    )
    if existing_code:
        prompt += "5. GEGARANDEERD SLAGEN op de bestaande code hierboven\n"
    prompt += (
        "\nGeef UITSLUITEND geldige JSON:\n"
        '{"assertions": ["assert f(0) == 0", "assert f(1) == 1"]}\n'
    )

    try:
        response, _ = vraag_ai_met_failover(
            prompt, task_type=TaskType.MATH_REASONING, exclude_providers=set(),
        )
        response = re.sub(r"^```(?:json)?\s*|\s*```$", "", response.strip(), flags=re.MULTILINE)
        data = json.loads(response, strict=False)
        asserts = data.get("assertions", []) if isinstance(data, dict) else []
        result = []
        for a in asserts:
            if not isinstance(a, str):
                continue
            s = a.strip()
            if not s.startswith("assert "):
                s = "assert " + s
            result.append(s)
        return result if len(result) >= 4 else None
    except Exception as e:
        print(f"  [AI-fout] {e}")
        return None


def _validate_assertions(assertions: list[str], existing_code: str | None) -> tuple[bool, str]:
    """Valideert dat assertions op bestaande code slagen."""
    if not existing_code:
        return True, "geen code om te valideren"
    for a in assertions:
        r = run_in_sandbox(existing_code, [a], timeout_seconds=5.0)
        if not r.passed:
            return False, f"assertie faalt op code: {a[:80]}"
    return True, "alle assertions slagen op code"


def fix_spec(path: str, dry_run: bool = False) -> dict:
    task_id = Path(path).stem
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # Is al OK?
    try:
        validate_spec(raw)
        return {"task_id": task_id, "status": "already_ok"}
    except SpecValidationError:
        pass

    # Mechanisch
    step1 = _mechanical(raw)
    try:
        validate_spec(step1)
        mechanical_ok = True
    except SpecValidationError:
        mechanical_ok = False

    # Zoek bestaande code
    fn = step1.get("function_name", task_id)
    code_path = f"src/{fn}.py"
    existing_code = Path(code_path).read_text() if os.path.exists(code_path) else None

    # AI-fix alleen als mechanisch niet genoeg was
    if not mechanical_ok:
        print(f"  {task_id}: mechanisch niet genoeg, AI-call...")
        ai_asserts = _ai_fix_assertions(step1, existing_code)
        if not ai_asserts:
            return {"task_id": task_id, "status": "ai_failed",
                    "detail": "geen geldige assertions van AI"}

        # Valideer tegen bestaande code
        valid, msg = _validate_assertions(ai_asserts, existing_code)
        if not valid:
            return {"task_id": task_id, "status": "ai_invalid", "detail": msg}

        step1["verification_assertions"] = ai_asserts

    # Finale validatie
    try:
        validate_spec(step1)
    except SpecValidationError as e:
        return {"task_id": task_id, "status": "still_fails",
                "detail": str(e)[:200]}

    # Schrijven
    if not dry_run:
        archive = Path("specs/archive")
        archive.mkdir(exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = archive / f"{task_id}_{ts}_pre_fix.json"
        backup.write_text(Path(path).read_text())
        Path(path).write_text(json.dumps(step1, indent=2, ensure_ascii=False))

    return {"task_id": task_id, "status": "fixed",
            "assertions": len(step1.get("verification_assertions", [])),
            "had_code": existing_code is not None}


def main():
    import sys
    dry = "--dry" in sys.argv
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--only="):
            only = a.split("=", 1)[1].split(",")

    specs = sorted(glob.glob("specs/*.json"))
    if only:
        specs = [s for s in specs if any(o in s for o in only)]

    print(f"=== Spec fixer ({'dry' if dry else 'live'}): {len(specs)} specs ===\n")
    counts = {}
    for path in specs:
        r = fix_spec(path, dry_run=dry)
        st = r["status"]
        counts[st] = counts.get(st, 0) + 1
        if st == "already_ok":
            continue
        print(f"{r['task_id']}: {st}")
        if "detail" in r:
            print(f"  ! {r['detail']}")
        if "assertions" in r:
            print(f"  ✓ {r['assertions']} assertions")
        if "had_code" in r and not r["had_code"]:
            print(f"  (geen bestaande code om te valideren)")

    print(f"\n=== SAMENVATTING ===")
    for k, v in counts.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
