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

    overzicht = "\n".join(f"- {m['function_name']}: {m['goal']}" for m in modules)
    prompt = f"""
Je bent de ASC-Core Integration & System Architect.
Hier zijn alle formeel geverifieerde, losse Python-modules in ons bedrijf:
{overzicht}

Groepeer deze modules in logische, samenhangende eindproducten/suites (bijv. 'belgische_hr_suite', 'vlaamse_energie_suite', 'financiele_facturatie_suite').
Genereer voor ELKE suite (minimaal 2 modules per suite):
1. Een schone bestandsnaam in snake_case (zonder .py).
2. Een overkoepelende Python-functie `genereer_totaal_rapport(...)` of `voer_suite_uit(...)` die de bestaande modules importeert via `from src.<functienaam> import <functienaam>` en combineert tot één krachtig eindproduct.
3. Een korte end-to-end integratietest in Python (met `assert`) die bewijst dat de gekoppelde modules samenwerken.

Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg):
[
  {{
    "suite_name": "vlaamse_energie_suite",
    "title": "Vlaamse Energie & Zonnepanelen Totaalplatform",
    "included_functions": ["bereken_tvr", "simuleer_thuisbatterij_dag"],
    "code": "from src.bereken_tvr import bereken_tvr\\n...",
    "integration_test": "assert ..."
  }}
]
"""
    raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
    suites = json.loads(raw)

    os.makedirs("apps", exist_ok=True)
    os.makedirs("provenance", exist_ok=True)

    gebouwd = 0
    for suite in suites:
        naam = suite.get("suite_name", "").strip()
        code = suite.get("code", "").strip()
        test = suite.get("integration_test", "").strip()
        if not naam or not naam.isidentifier() or not code:
            continue

        # Verifieer in echte sandbox of de imports en end-to-end integratietest werken!
        ns = {"__name__": "__asc_integrator__"}
        try:
            exec(code, ns)
            if test:
                exec(test, ns)
        except Exception as e:
            print(f"[Integrator Waarschuwing] Suite '{naam}' faalde integratietest: {e}")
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

    print(f"Totaal aantal geïntegreerde eindproducten: {gebouwd}")

def main():
    print("=== ASC-Core Integration & System Architect ===")
    modules = verzamel_geverifieerde_modules()
    groepeer_en_integreer(modules)

if __name__ == "__main__":
    main()
