import os
import sys
import glob
import json
import re

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

def herstel_foutieve_spec(spec: dict, audit: dict, nieuwe_versie: str) -> dict | None:
    laatste = audit["attempts"][-1] if audit.get("attempts") else {}
    fout = laatste.get("details", "")

    prompt = f"""
Je bent de METIS Specification Auditor (Adequacy Gate).
Een code-kandidaat werd afgewezen door de verificatie-gate met deze foutmelding:
{fout}

Hier is de huidige specificatie:
{json.dumps(spec, indent=2)}

BELANGRIJKE INSTRUCTIE VOOR HERSTEL:
1. Vaak zit de fout in een wiskundig onmogelijk testvoorbeeld in 'verification_assertions' (bijvoorbeeld een verkeerd berekend bedrag, of bij een Belgisch rijksregisternummer een foutieve datum/modulo-97 zoals '20000101019' — voor 1985-07-31 is 850731035 % 97 = 71, 97-71 = 26 -> '85073103526', en voor 2000-01-01 is 2000101001 % 97 = 49, 97-49 = 48 -> '00010100148').
2. Vervang ELKE twijfelachtige of foutieve assert-regel door 100% wiskundig gegarandeerde voorbeelden die exact overeenkomen met de tekst in 'goal' en 'constraints'.
3. Voeg ook een heldere `"implementation_hint"` toe zodat de developer-agent geen randgevallen mist.

Geef de bijgewerkte, volledige JSON-specificatie terug (met `"version"` op "{nieuwe_versie}").
Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg).
"""
    raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
    print(f"Specificatie verrijkt/hersteld door: {model_id} -> {nieuwe_versie}")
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

        huidige_versie = str(spec.get("version", "1.0"))
        if huidige_versie not in ("1.0", "1.1"):
            print(f"Spec {tid} is al 2x herzien ({huidige_versie}), vereist menselijke review.")
            continue

        volgende_versie = "1.1" if huidige_versie == "1.0" else "1.2"
        print(f"Auditor onderzoekt afgewezen taak {tid} ({huidige_versie} -> {volgende_versie})...")
        nieuwe_spec = herstel_foutieve_spec(spec, audit, volgende_versie)
        if nieuwe_spec:
            nieuwe_spec["version"] = volgende_versie
            with open(spec_pad, "w", encoding="utf-8") as f:
                json.dump(nieuwe_spec, f, indent=2)
            os.remove(audit_pad)
            hersteld += 1
            print(f"SUCCESS: Specificatie {tid} herzien ({volgende_versie}) en vrijgegeven voor herstart!")

    print(f"Totaal aantal herstelde specificaties: {hersteld}")

if __name__ == "__main__":
    main()
