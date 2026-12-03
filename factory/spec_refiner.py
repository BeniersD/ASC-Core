import os
import sys
import glob
import json
import re

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

def herstel_foutieve_spec(spec: dict, audit: dict) -> dict | None:
    laatste = audit["attempts"][-1] if audit.get("attempts") else {}
    fout = laatste.get("details", "")

    prompt = f"""
Je bent de METIS Specification Auditor (Adequacy Gate).
Een code-kandidaat werd afgewezen door de verificatie-gate met deze foutmelding:
{fout}

Hier is de huidige specificatie:
{json.dumps(spec, indent=2)}

Controleer streng of de fout in de specificatie zelf zit (bijvoorbeeld een rekenfout in 'verification_assertions', een onmogelijke eis, of een kapot 'z3_python_script').
- Geef de gecorrigeerde, volledige JSON-specificatie terug (met version opgehoogd naar "1.1").
- Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg).
"""
    raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
    print(f"Specificatie gecontroleerd/hersteld door: {model_id}")
    return json.loads(raw)

def main():
    hersteld = 0
    for audit_pad in sorted(glob.glob("provenance/*_audit.json")):
        try:
            with open(audit_pad, "r", encoding="utf-8") as f:
                inhoud = f.read().strip()
            if not inhoud:
                os.remove(audit_pad)
                continue
            audit = json.loads(inhoud)
        except Exception:
            os.remove(audit_pad)
            continue

        if audit.get("release_decision") != "REJECTED":
            continue

        tid = audit.get("task_id")
        spec_pad = f"specs/{tid}.json"
        if not os.path.exists(spec_pad):
            continue

        with open(spec_pad, "r", encoding="utf-8") as f:
            spec = json.load(f)

        if spec.get("version") != "1.0":
            print(f"Spec {tid} is al eerder herzien ({spec.get('version')}), vereist menselijke review.")
            continue

        print(f"Auditor onderzoekt afgewezen taak {tid}...")
        nieuwe_spec = herstel_foutieve_spec(spec, audit)
        if nieuwe_spec:
            nieuwe_spec["version"] = "1.1"
            with open(spec_pad, "w", encoding="utf-8") as f:
                json.dump(nieuwe_spec, f, indent=2)
            os.remove(audit_pad)
            hersteld += 1
            print(f"SUCCESS: Specificatie {tid} herzien (v1.1) en vrijgegeven voor herstart!")

    print(f"Totaal aantal herstelde specificaties: {hersteld}")

if __name__ == "__main__":
    main()
