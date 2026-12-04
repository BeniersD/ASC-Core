import os
import sys
import glob
import json
import re
import hashlib
import z3

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

MAX_REVISIES = 10

def bereken_spec_fingerprint(spec: dict) -> str:
    """Berekent een hash van de inhoudelijke eisen (los van versienummer en historie)."""
    kern = {
        "function_name": spec.get("function_name"),
        "goal": spec.get("goal"),
        "constraints": spec.get("constraints"),
        "verification_assertions": spec.get("verification_assertions"),
        "z3_formal_check": spec.get("z3_formal_check"),
        "implementation_hint": spec.get("implementation_hint"),
    }
    return hashlib.sha256(json.dumps(kern, sort_keys=True).encode("utf-8")).hexdigest()

def valideer_spec_wiskundig(spec: dict, referentie_code: str) -> tuple[bool, str]:
    """Controleert in echte Python + Z3 of de nieuwe spec 100% consistent is."""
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
            return False, f"Assertion '{assertion}' klopt niet met referentie-code: {e}"

    z3_script = spec.get("z3_formal_check", {}).get("z3_python_script", "")
    if z3_script:
        try:
            exec(z3_script, namespace)
        except Exception as e:
            return False, f"Z3 check in nieuwe spec is ongeldig: {e}"

    return True, "Spec is 100% wiskundig en functioneel consistent."

def herstel_foutieve_spec(spec: dict, audit: dict, nieuwe_versie: str, eerdere_hashes: list[str]) -> dict | None:
    """Evolutionaire Spec-Auditor: dwingt inhoudelijke vooruitgang af en blokkeert identieke herhalingen."""
    pogingen_tekst = json.dumps(audit.get("attempts", []), indent=2)
    eerdere_diagnoses = spec.get("evolution_log", [])
    interne_fout = ""

    for poging in range(1, 5):
        prompt = f"""
Je bent de METIS Evolutionaire Specification Auditor (Generatie {nieuwe_versie}, max {MAX_REVISIES}).
Een taak werd afgewezen door de verificatie-gate.

Huidige specificatie:
{json.dumps(spec, indent=2)}

Eerdere evolutie-stappen (herhaal deze fouten NIET!):
{json.dumps(eerdere_diagnoses, indent=2)}

Audit-logboek van laatste mislukte code-pogingen:
{pogingen_tekst}
"""
        if interne_fout:
            prompt += f"\nLET OP - Vorige voorstel afgekeurd: {interne_fout}\nJe MOET een wezenlijk andere, betere specificatie maken!"

        prompt += f"""
Voer een evolutionaire verbetering uit:
1. Zoek de exacte reden waarom de tests of kwaliteitseisen faalden (rekenfout in assertions, dubbelzinnige input-eisen, te complexe structuur).
2. Pas 'constraints', 'verification_assertions' en 'implementation_hint' substantieel aan zodat de opdracht glashelder en 100% oplosbaar wordt.
3. Schrijf een schone Python 'reference_implementation' en bewijs dat alle 'verification_assertions' hiermee slagen.

Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg):
{{
  "diagnosis": "Wat deze generatie wezenlijk verbetert t.o.v. vorige versies",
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

            # Anti-herhaling check: is deze spec inhoudelijk echt nieuw?
            nieuwe_fp = bereken_spec_fingerprint(nieuwe_spec)
            if nieuwe_fp in eerdere_hashes:
                interne_fout = "Stagnatie: deze specificatie is inhoudelijk IDENTIEK aan een eerdere versie. Kies een fundamenteel andere formulering of vereenvoudig de edge-cases!"
                print(f"[Evolution Stagnation Guard] Identieke herhaling geblokkeerd voor {spec.get('task_id')}.")
                continue

            # Wiskundige & functionele consistentiecheck in echte Python + Z3
            ok, bericht = valideer_spec_wiskundig(nieuwe_spec, ref_code)
            if ok:
                diagnose = resultaat.get("diagnosis", "Verbeterd")
                nieuwe_spec["version"] = nieuwe_versie
                nieuwe_spec["spec_history_hashes"] = eerdere_hashes + [nieuwe_fp]
                nieuwe_spec["evolution_log"] = eerdere_diagnoses + [f"v{nieuwe_versie} ({model_id}): {diagnose}"]
                print(f"[Evolution Verified v{nieuwe_versie} via {model_id}] {diagnose}")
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

        huidige_versie_str = str(spec.get("version", "1.0"))
        try:
            revisie_nummer = int(huidige_versie_str.split(".")[1])
        except Exception:
            revisie_nummer = 0

        if revisie_nummer >= MAX_REVISIES:
            print(f"Spec {tid} heeft de limiet van {MAX_REVISIES} evolutionaire generaties bereikt.")
            continue

        eerdere_hashes = spec.get("spec_history_hashes", [])
        huidige_fp = bereken_spec_fingerprint(spec)
        if huidige_fp not in eerdere_hashes:
            eerdere_hashes.append(huidige_fp)

        volgende_versie = f"1.{revisie_nummer + 1}"
        print(f"Evolutionaire Auditor onderzoekt {tid} (v{huidige_versie_str} -> v{volgende_versie})...")
        nieuwe_spec = herstel_foutieve_spec(spec, audit, volgende_versie, eerdere_hashes)

        if nieuwe_spec:
            with open(spec_pad, "w", encoding="utf-8") as f:
                json.dump(nieuwe_spec, f, indent=2)
            os.remove(audit_pad)
            hersteld += 1
            print(f"SUCCESS: Specificatie {tid} geëvolueerd naar v{volgende_versie}!")
        else:
            print(f"STAGNATED: Geen wezenlijk nieuwe verbetering meer mogelijk voor {tid}.")

    print(f"Totaal aantal evolutionair herstelde specificaties: {hersteld}")

if __name__ == "__main__":
    main()
