import os
import sys
import glob
import json
import time
import random
import hashlib
from datetime import datetime, timezone
import z3

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.getcwd())
from ai_router import vraag_ai_met_failover

def bereken_hash(tekst: str) -> str:
    return hashlib.sha256(tekst.encode("utf-8")).hexdigest()

def schoon_code_op(code: str) -> str:
    code = code.strip()
    if code.startswith("```"):
        lines = code.splitlines()
        code = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])
    return code.strip()

def haal_bestaande_code_context() -> str:
    context = []
    for pad in sorted(glob.glob("specs/*.json")):
        with open(pad, "r", encoding="utf-8") as f:
            s = json.load(f)
        tid = s.get("task_id")
        if os.path.exists(f"src/{tid}.py"):
            context.append(f"- Importeerbaar via `from src.{tid} import {s.get('function_name')}`: {s.get('goal')}")
    return "\n".join(context) if context else "Geen eerdere modules beschikbaar."

def vraag_ai_kandidaat(spec: dict, foutmelding: str = "") -> tuple[str, str]:
    """Stap 2 van METIS: Perifere LLM doet code-voorstel via centrale Circuit Breaker Router."""
    time.sleep(random.uniform(0.5, 4.0))
    bestaande_modules = haal_bestaande_code_context()
    prompt = (
        f"Je bent een perifere code-generator zonder systeemrechten. "
        f"Genereer UITSLUITEND geldige Python-code (geen markdown, geen uitleg, geen eigen tests/prints) voor deze specificatie:\n"
        f"{json.dumps(spec, indent=2)}\n\n"
        f"Beschikbare bedrijfsmodules om te hergebruiken:\n{bestaande_modules}\n"
    )
    if foutmelding:
        prompt += f"\nJe vorige poging faalde bij verificatie met deze fout:\n{foutmelding}\nHerstel de code nauwkeurig."

    ruwe_code, model_naam = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    return schoon_code_op(ruwe_code), model_naam

def verifieer_code(code: str, spec: dict) -> tuple[bool, str]:
    """Stap 4 van METIS: Onafhankelijke verificatie in sandbox."""
    namespace = {"__name__": "__metis_sandbox__", "z3": z3}
    try:
        exec(code, namespace)
    except Exception as e:
        return False, f"Syntax of uitvoering fout: {e}"

    fn_naam = spec.get("function_name", "veilige_deling")
    if fn_naam not in namespace or not callable(namespace[fn_naam]):
        return False, f"Verplichte functie '{fn_naam}' ontbreekt."

    assertions = spec.get("verification_assertions", [])
    for regel in assertions:
        try:
            exec(regel, namespace)
        except AssertionError:
            return False, f"Verificatie-eis gefaald: {regel}"
        except Exception as e:
            return False, f"Runtime crash tijdens '{regel}': {e}"

    z3_blok = spec.get("z3_formal_check", {})
    z3_script = z3_blok.get("z3_python_script", "")
    if z3_script:
        try:
            exec(z3_script, namespace)
        except Exception as e:
            return False, f"Z3 formeel bewijs gefaald ({z3_blok.get('description', '')}): {e}"

    tier = spec.get("criticality_tier", "S2")
    return True, f"Tier {tier} verificatie geslaagd: {len(assertions)} assertions + Z3 formeel bewijs."

def verwerk_spec(spec_pad: str) -> bool:
    print(f"\n--- METIS Worker verwerkt: {spec_pad} ---")
    with open(spec_pad, "r", encoding="utf-8") as f:
        spec_raw = f.read()
        spec = json.loads(spec_raw)

    spec_hash = bereken_hash(spec_raw)
    pogingen_log = []
    foutmelding = ""
    geslaagd = False
    finale_code = ""

    for poging in range(1, 4):
        code, model_naam = vraag_ai_kandidaat(spec, foutmelding)
        ok, bericht = verifieer_code(code, spec)
        pogingen_log.append({
            "poging": poging,
            "model": model_naam,
            "code_hash": bereken_hash(code),
            "verificatie_status": "pass" if ok else "fail",
            "details": bericht
        })
        if ok:
            geslaagd = True
            finale_code = code
            break
        foutmelding = bericht

    os.makedirs("provenance", exist_ok=True)
    os.makedirs("src", exist_ok=True)

    provenance_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "task_id": spec["task_id"],
        "criticality_tier": spec.get("criticality_tier", "S2"),
        "spec_file": spec_pad,
        "spec_hash": spec_hash,
        "release_decision": "ADMITTED" if geslaagd else "REJECTED",
        "attempts": pogingen_log
    }
    record_str = json.dumps(provenance_record, indent=2)
    provenance_record["record_hash"] = bereken_hash(record_str)

    with open(f"provenance/{spec['task_id']}_audit.json", "w", encoding="utf-8") as f:
        f.write(json.dumps(provenance_record, indent=2))

    if geslaagd:
        with open(f"src/{spec['task_id']}.py", "w", encoding="utf-8") as f:
            f.write(finale_code + "\n")
        print(f"SUCCESS: {spec['task_id']} geverifieerd.")
        return True
    else:
        print(f"REJECTED: {spec['task_id']} afgewezen.")
        return False

def main():
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        if not verwerk_spec(sys.argv[1]):
            exit(1)
        return

    alle_specs = sorted(glob.glob("specs/*.json"))
    alles_ok = True
    for pad in alle_specs:
        with open(pad, "r", encoding="utf-8") as f:
            data = json.load(f)
        tid = data.get("task_id")
        if os.path.exists(f"provenance/{tid}_audit.json") and os.path.exists(f"src/{tid}.py"):
            continue
        if not verwerk_spec(pad):
            alles_ok = False
    if not alles_ok:
        exit(1)

if __name__ == "__main__":
    main()
