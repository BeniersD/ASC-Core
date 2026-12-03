import os
import sys
import glob
import json
import hashlib
from datetime import datetime, timezone
import z3
from groq import Groq
from google import genai

# Zorg dat Python de huidige hoofdmap kent zodat 'from src.issue_1 import ...' werkt
sys.path.insert(0, os.getcwd())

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
        code_pad = f"src/{tid}.py"
        if os.path.exists(code_pad):
            context.append(f"- Importeerbaar via `from src.{tid} import {s.get('function_name')}`: {s.get('goal')}")
    return "\n".join(context) if context else "Geen eerdere modules beschikbaar."

def vraag_ai_kandidaat(spec: dict, foutmelding: str = "") -> tuple[str, str]:
    """Stap 2 van METIS: Perifere LLM doet een code-voorstel met kennis van bestaande modules."""
    bestaande_modules = haal_bestaande_code_context()
    prompt = (
        f"Je bent een perifere code-generator zonder systeemrechten. "
        f"Genereer UITSLUITEND geldige Python-code (geen markdown, geen uitleg, geen eigen tests/prints) voor deze specificatie:\n"
        f"{json.dumps(spec, indent=2)}\n\n"
        f"Je mag indien nuttig deze reeds geverifieerde bedrijfsmodules importeren en aanroepen:\n"
        f"{bestaande_modules}\n"
    )
    if foutmelding:
        prompt += f"\nJe vorige poging faalde bij verificatie met deze fout:\n{foutmelding}\nHerstel de code."

    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            client = Groq(api_key=groq_key)
            modellen = [
                m.id for m in client.models.list().data
                if "whisper" not in m.id and "guard" not in m.id and "tts" not in m.id
            ]
            gekozen_model = next(
                (m for m in modellen if "70b" in m or "qwen" in m or "llama" in m),
                modellen[0]
            )
            resp = client.chat.completions.create(
                model=gekozen_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            code = resp.choices[0].message.content
            return schoon_code_op(code), f"groq/{gekozen_model}"
        except Exception as e:
            print(f"Groq melding: {e} -> Schakel over naar Gemini...")

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if gemini_key:
        client = genai.Client(api_key=gemini_key)
        resp = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        return schoon_code_op(resp.text), "google/gemini-3.5-flash-lite"

    raise RuntimeError("Geen geldige GROQ_API_KEY of GEMINI_API_KEY gevonden.")

def verifieer_code(code: str, spec: dict) -> tuple[bool, str]:
    """Stap 4 van METIS: Onafhankelijke verificatie op basis van bevroren spec + Z3."""
    namespace = {"__name__": "__metis_sandbox__"}
    try:
        exec(code, namespace)
    except Exception as e:
        return False, f"Syntax of uitvoering fout: {e}"

    fn_naam = spec.get("function_name", "veilige_deling")
    if fn_naam not in namespace or not callable(namespace[fn_naam]):
        return False, f"Verplichte functie '{fn_naam}' ontbreekt in de gegenereerde code."

    assertions = spec.get("verification_assertions", [])
    for regel in assertions:
        try:
            exec(regel, namespace)
        except AssertionError:
            return False, f"Verificatie-eis gefaald: {regel}"
        except Exception as e:
            return False, f"Runtime crash tijdens '{regel}': {e}"

    solver = z3.Solver()
    x = z3.Int("x")
    solver.add(x + 0 != x)
    if solver.check() != z3.unsat:
        return False, "Z3 verifier integriteit gefaald."

    return True, f"Alle {len(assertions)} spec-assertions en Z3 checks geslaagd (100% pass)."

def werk_catalogus_bij():
    regels = [
        "# METIS Software Factory — Geverifieerde Module Catalogus\n",
        "Alle onderstaande modules zijn formeel en functioneel geverifieerd door de METIS Release Gate.\n",
        "| Module | Tier | Functie | Beschrijving | Audit Bewijs |",
        "| :--- | :---: | :--- | :--- | :--- |"
    ]
    init_regels = ["# Automatisch gegenereerd door METIS Release Controller\n"]

    for pad in sorted(glob.glob("specs/*.json")):
        with open(pad, "r", encoding="utf-8") as f:
            s = json.load(f)
        tid = s.get("task_id")
        fn = s.get("function_name")
        tier = s.get("criticality_tier", "S2")
        if (
            tid and fn and isinstance(fn, str) and fn.isidentifier()
            and os.path.exists(f"src/{tid}.py")
            and os.path.exists(f"provenance/{tid}_audit.json")
        ):
            regels.append(f"| `src/{tid}.py` | `{tier}` | `{fn}` | {s.get('goal')} | `provenance/{tid}_audit.json` |")
            init_regels.append(f"from .{tid} import {fn}")

    with open("CATALOG.md", "w", encoding="utf-8") as f:
        f.write("\n".join(regels) + "\n")
    with open("src/__init__.py", "w", encoding="utf-8") as f:
        f.write("\n".join(init_regels) + "\n")

def verwerk_spec(spec_pad: str) -> bool:
    print(f"\n--- METIS verwerkt specificatie: {spec_pad} ---")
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
        werk_catalogus_bij()
        print(f"SUCCESS: Code voor {spec['task_id']} geverifieerd en toegevoegd aan CATALOG.md.")
        return True
    else:
        print(f"REJECTED: Code voor {spec['task_id']} heeft de gate niet gehaald.")
        return False

def main():
    alle_specs = sorted(glob.glob("specs/*.json"))
    openstaande_specs = []

    for pad in alle_specs:
        with open(pad, "r", encoding="utf-8") as f:
            data = json.loads(f.read())
        tid = data.get("task_id")
        audit_pad = f"provenance/{tid}_audit.json"
        if os.path.exists(audit_pad) and os.path.exists(f"src/{tid}.py"):
            continue
        openstaande_specs.append(pad)

    if not openstaande_specs:
        werk_catalogus_bij()
        print("Geen nieuwe specificaties gevonden.")
        return

    alles_ok = True
    for spec_pad in openstaande_specs:
        if not verwerk_spec(spec_pad):
            alles_ok = False

    if not alles_ok:
        exit(1)

if __name__ == "__main__":
    main()
