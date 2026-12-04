import os
import sys
import glob
import json
import re
import hashlib
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.getcwd())
from ai_router import vraag_ai_met_failover

def verzamel_geverifieerde_modules() -> list[dict]:
    modules = []
    for spec_pad in sorted(glob.glob("specs/*.json")):
        with open(spec_pad, "r", encoding="utf-8") as f:
            spec = json.load(f)
        tid = spec.get("task_id")
        fn = spec.get("function_name", tid)
        audit_pad = f"provenance/{tid}_audit.json"
        src_pad = f"src/{fn}.py"
        if os.path.exists(audit_pad) and os.path.exists(src_pad):
            with open(audit_pad, "r", encoding="utf-8") as af:
                audit = json.load(af)
            if audit.get("release_decision") == "ADMITTED":
                with open(src_pad, "r", encoding="utf-8") as sf:
                    code = sf.read()
                modules.append({
                    "task_id": tid,
                    "function_name": fn,
                    "goal": spec.get("goal", ""),
                    "code": code
                })
    return modules

def groepeer_en_integreer(modules: list[dict]):
    if len(modules) < 2:
        print("Te weinig modules om te integreren.")
        return

    # Geef de Integration Architect de EXACTE Python-code en functiesignaturen van elke module!
    overzicht_blokken = []
    for m in modules:
        overzicht_blokken.append(
            f"### Module: `from src.{m['function_name']} import {m['function_name']}`\n"
            f"Doel: {m['goal']}\n"
            f"Code:\n{m['code'].strip()}\n"
        )
    volledig_overzicht = "\n".join(overzicht_blokken)

    fout_feedback = ""
    suites = []
    model_id = "AI-Integrator"

    for poging in range(1, 4):
        prompt = f"""
Je bent de ASC-Core Integration & System Architect.
Hier is de EXACTE broncode van alle geverifieerde modules in ons bedrijf (let goed op de exacte parameternamen, aantallen en retourtypes!):

{volledig_overzicht}

Groepeer deze modules in logische eindproducten/suites (bijv. 'belgische_hr_suite', 'vlaamse_energie_suite', 'financiele_facturatie_suite').
Regels voor ELKE suite (minimaal 2 modules per suite):
1. Importeer functies UITSLUITEND via `from src.<functienaam> import <functienaam>` (gebruik NOOIT `src.issue_X`).
2. Roep elke geïmporteerde functie aan met de EXACTE parameters uit bovenstaande code.
3. Schrijf een overkoepelende functie `voer_suite_uit(...)` die de resultaten bundelt in een overzichtelijk `dict`-rapport.
4. Schrijf een waterdichte `integration_test` met `assert` die echt werkt zonder fouten.
"""
        if fout_feedback:
            prompt += f"\nVorige integratiepoging had deze fouten, herstel dit nauwkeurig:\n{fout_feedback}"

        prompt += """
Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg):
[
  {
    "suite_name": "vlaamse_energie_suite",
    "title": "Vlaamse Energie & Zonnepanelen Totaalplatform",
    "included_functions": ["bereken_tvr", "simuleer_thuisbatterij_dag"],
    "code": "from src.bereken_tvr import bereken_tvr\\n...",
    "integration_test": "assert ..."
  }
]
"""
        raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
        raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
        suites = json.loads(raw)

        os.makedirs("apps", exist_ok=True)
        os.makedirs("provenance", exist_ok=True)

        gebouwd = 0
        fouten_lijst = []

        for suite in suites:
            naam = suite.get("suite_name", "").strip()
            code = suite.get("code", "").strip()
            test = suite.get("integration_test", "").strip()
            if not naam or not naam.isidentifier() or not code:
                continue

            ns = {"__name__": "__asc_integrator__"}
            try:
                exec(code, ns)
                if test:
                    exec(test, ns)
            except Exception as e:
                fouten_lijst.append(f"Suite '{naam}' faalde: {e}")
                print(f"[Integrator Poging {poging}] Suite '{naam}' faalde: {e}")
                continue

            app_pad = f"apps/{naam}.py"
            with open(app_pad, "w", encoding="utf-8") as f:
                f.write(f'"""\nASC-Core Integrated Application: {suite.get("title", naam)}\nGegenereerd & Geverifieerd door: {model_id}\n"""\n\n{code}\n')

            rapport = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "suite_name": naam,
                "title": suite.get("title", naam),
                "included_functions": suite.get("included_functions", []),
                "architect_model": model_id,
                "integration_status": "VERIFIED",
                "app_hash": hashlib.sha256(code.encode("utf-8")).hexdigest()
            }
            with open(f"provenance/app_{naam}_audit.json", "w", encoding="utf-8") as af:
                json.dump(rapport, af, indent=2)

            gebouwd += 1
            print(f"SUCCESS: Geïntegreerde applicatie opgeleverd op {app_pad}")

        if not fouten_lijst:
            break
        fout_feedback = "\n".join(fouten_lijst)

    print(f"Totaal aantal geïntegreerde eindproducten: {gebouwd}")


def main():
    print("=== ASC-Core Integration & System Architect ===")
    modules = verzamel_geverifieerde_modules()
    groepeer_en_integreer(modules)

if __name__ == "__main__":
    main()
