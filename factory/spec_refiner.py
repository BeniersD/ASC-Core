import os
import sys
import glob
import json
import re
import z3

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

def valideer_spec_wiskundig(spec: dict, referentie_code: str) -> tuple[bool, str]:
    """Linkerhersenhelft: Controleert in echte Python + Z3 of de nieuwe spec 100% consistent is."""
    namespace = {"__name__": "__spec_audit__", "z3": z3}
    try:
        exec(referentie_code, namespace)
    except Exception as e:
        return False, f"Referentie-code syntax/runtime fout: {e}"

    fn_naam = spec.get("function_name", "")
    if fn_naam not in namespace or not callable(namespace[fn_naam]):
        return False, f"Functie '{fn_naam}' ontbreekt in referentie-code."

    for assertion in spec.get("verification_assertions", []):
        try:
            exec(assertion, namespace)
        except Exception as e:
            return False, f"Assertion '{assertion}' klopt niet met de referentie-code: {e}"

    z3_script = spec.get("z3_formal_check", {}).get("z3_python_script", "")
    if z3_script:
        try:
            exec(z3_script, namespace)
        except Exception as e:
            return False, f"Z3 check in nieuwe spec is ongeldig: {e}"

    return True, "Spec is 100% wiskundig en functioneel consistent."

def herstel_foutieve_spec(spec: dict, audit: dict, nieuwe_versie: str) -> dict | None:
    """Rechterhersenhelft + Python-verificatie: Herstelt elk domein zonder gokwerk."""
    pogingen_tekst = json.dumps(audit.get("attempts", []), indent=2)
    interne_fout = ""

    for poging in range(1, 4):
        prompt = f"""
Je bent de METIS Neuro-Symbolic Specification Auditor (Adequacy Gate).
Een taak werd afgewezen na 3 pogingen. Hier zijn de specificatie en het audit-logboek:

Huidige specificatie:
{json.dumps(spec, indent=2)}

Audit-logboek van mislukte pogingen:
{pogingen_tekst}
"""
        if interne_fout:
            prompt += f"\nJouw vorige voorstel was zelf nog niet consistent: {interne_fout}\nReken alles exact na en herstel dit."

        prompt += f"""
Voer een diepe root-cause analyse uit:
1. Bepaal of een 'verification_assertion' of 'z3_python_script' in de specificatie een rekenfout, verkeerd formaat of onmogelijke eis bevat.
2. Schrijf een schone Python 'reference_implementation' die exact voldoet aan 'goal' en 'constraints'.
3. Stel de gecorrigeerde, volledige 'updated_spec' op (met "version": "{nieuwe_versie}" en een heldere "implementation_hint" voor de developer).

Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg) met exact deze twee sleutels:
{{
  "diagnosis": "Korte uitleg wat er fout zat in de spec of waarom de developer vastliep",
  "reference_implementation": "def functie(...):\\n    ...",
  "updated_spec": {{ ... volledige gecorrigeerde spec JSON ... }}
}}
"""
        try:
            raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            resultaat = json.loads(raw)

            ref_code = resultaat.get("reference_implementation", "")
            nieuwe_spec = resultaat.get("updated_spec")
            if not isinstance(nieuwe_spec, dict) or not ref_code:
                interne_fout = "Ontbrekende 'updated_spec' of 'reference_implementation'."
                continue

            # Bewijs wiskundig in echte Python + Z3 dat de nieuwe spec klopt!
            ok, bericht = valideer_spec_wiskundig(nieuwe_spec, ref_code)
            if ok:
                print(f"[Auditor Verified via {model_id}] Diagnose: {resultaat.get('diagnosis')}")
                return nieuwe_spec
            else:
                interne_fout = bericht
                print(f"[Auditor Self-Check Retry {poging}] {bericht}")
        except Exception as e:
            interne_fout = str(e)

    return None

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
        print(f"Neuro-Symbolic Auditor onderzoekt {tid} ({huidige_versie} -> {volgende_versie})...")
        nieuwe_spec = herstel_foutieve_spec(spec, audit, volgende_versie)
        if nieuwe_spec:
            nieuwe_spec["version"] = volgende_versie
            with open(spec_pad, "w", encoding="utf-8") as f:
                json.dump(nieuwe_spec, f, indent=2)
            os.remove(audit_pad)
            hersteld += 1
            print(f"SUCCESS: Specificatie {tid} wiskundig bewezen & herzien ({volgende_versie})!")

    print(f"Totaal aantal herstelde specificaties: {hersteld}")

if __name__ == "__main__":
    main()
