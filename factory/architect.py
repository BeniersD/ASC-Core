import os
import sys
import glob
import json
import re

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

def laad_organisatie_context() -> str:
    if os.path.exists("org/organization.json"):
        with open("org/organization.json", "r", encoding="utf-8") as f:
            org = json.load(f)
        rollen = "\n".join(f"- {r['title']}: {r['mandate']}" for r in org.get("active_roles", []))
        beleid = org.get("quality_policy", {})
        return f"Organisatie v{org.get('org_version')} | Streef-mutatiescore: {beleid.get('target_mutation_score_pct', 85)}%\nActieve Rollen:\n{rollen}"
    return "Standaard ASC-Core Organisatie"

def haal_bestaande_modules_op() -> str:
    overzicht = []
    for pad in sorted(glob.glob("specs/*.json")):
        with open(pad, "r", encoding="utf-8") as f:
            s = json.load(f)
        tid = s.get("task_id")
        fn = s.get("function_name", tid)
        if os.path.exists(f"src/{fn}.py"):
            overzicht.append(f"- from src.{fn} import {fn}  # {s.get('goal')}")

    return "\n".join(overzicht) if overzicht else "Nog geen bestaande modules."

def vraag_ai_spec(issue_nummer: str, titel: str, beschrijving: str) -> dict:
    bestaande = haal_bestaande_modules_op()
    org_ctx = laad_organisatie_context()
    prompt = f"""
Je bent de ASC-Core Specification Architect (Stage 1).
Houd verplicht rekening met de actieve bedrijfsrollen en kwaliteitsdoelen:
{org_ctx}

Vertaal de gebruikerswens naar een strikte, formeel verifieerbare JSON-specificatie voor een Python-module.

Bestaande geverifieerde modules in dit bedrijf (mogen geïmporteerd en hergebruikt worden!):
{bestaande}

Nieuw Issue #{issue_nummer}: {titel}
Details: {beschrijving}

Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg) met exact deze structuur:
{{
  "task_id": "issue_{issue_nummer}",
  "version": "1.0",
  "criticality_tier": "S2",
  "function_name": "korte_snake_case_functienaam",
  "goal": "heldere beschrijving van wat de functie doet inclusief type-hints",
  "constraints": [
    "eis 1",
    "eis 2"
  ],
  "verification_assertions": [
    "assert functie_naam(input1) == verwacht1",
    "assert functie_naam(input2) == verwacht2"
  ],
  "z3_formal_check": {{
    "description": "Korte uitleg van de wiskundige/logische invariant die Z3 moet bewijzen",
    "z3_python_script": "solver = z3.Solver()\\nx = z3.Real('x')\\nsolver.add(x > 0, x < 0)\\nassert solver.check() == z3.unsat"
  }}
}}
Zorg dat 'verification_assertions' 4 tot 6 regels bevat die ALLEMAAL beginnen met 'assert '.
GEEN try/except-blokken, GEEN if-statements, GEEN variabelen, GEEN andere Python-constructies.
Elke regel is exact één assert-statement: "assert functie_naam(args) == verwachte_waarde".
Om exception-gedrag te testen gebruik je GEEN try/except — de assertions testen alleen
normale uitkomsten. Tests voor ongeldige input komen later via spec_refiner.
"""
    for poging in range(1, 4):
        try:
            raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            print(f"Specificatie opgesteld door: {model_id}")
            return json.loads(raw, strict=False)
        except Exception as e:
            print(f"[Architect Poging {poging}] Ongeldige JSON, opnieuw proberen: {e}")
    raise RuntimeError("Kon geen geldige JSON-specificatie genereren na 3 pogingen.")


def main():
    issue_num = os.environ.get("ISSUE_NUMBER", "0")
    titel = os.environ.get("ISSUE_TITLE", "")
    body = os.environ.get("ISSUE_BODY", "")

    spec = vraag_ai_spec(issue_num, titel, body)
    os.makedirs("specs", exist_ok=True)
    pad = f"specs/issue_{issue_num}.json"
    with open(pad, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2)
    print(f"SUCCESS: Specificatie (Tier {spec.get('criticality_tier', 'S2')}) bevroren op {pad}")

if __name__ == "__main__":
    main()
