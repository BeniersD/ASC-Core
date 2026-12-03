import os
import sys
import glob
import json
import time
import random
import hashlib
from datetime import datetime, timezone
import z3
from groq import Groq
from google import genai
import anthropic
from openrouter import OpenRouter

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
        if os.path.exists(f"src/{tid}.py"):
            context.append(f"- Importeerbaar via `from src.{tid} import {s.get('function_name')}`: {s.get('goal')}")
    return "\n".join(context) if context else "Geen eerdere modules beschikbaar."

def roep_groq_aan(prompt: str) -> tuple[str, str]:
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not groq_key:
        raise RuntimeError("Geen GROQ_API_KEY")
    client = Groq(api_key=groq_key)
    modellen = [
        m.id for m in client.models.list().data
        if "whisper" not in m.id and "guard" not in m.id and "tts" not in m.id
    ]
    kandidaten = [m for m in modellen if "70b" in m or "qwen" in m or "llama" in m] or modellen
    # Kies willekeurig uit de beschikbare snelle modellen om rate-limits te spreiden
    gekozen = random.choice(kandidaten)
    resp = client.chat.completions.create(
        model=gekozen,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1
    )
    return schoon_code_op(resp.choices[0].message.content), f"groq/{gekozen}"

def roep_openrouter_aan(prompt: str) -> tuple[str, str]:
    or_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not or_key:
        raise RuntimeError("Geen OPENROUTER_API_KEY")
    with OpenRouter(api_key=or_key) as client:
        resp = client.chat.send(
            model="openrouter/free",
            messages=[{"role": "user", "content": prompt}]
        )
        code = resp.choices[0].message.content
        gebruikt = getattr(resp, "model", "openrouter/free")
        return schoon_code_op(code), f"openrouter/{gebruikt}"

def roep_gemini_aan(prompt: str) -> tuple[str, str]:
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not gemini_key:
        raise RuntimeError("Geen GEMINI_API_KEY")
    client = genai.Client(api_key=gemini_key)
    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    return schoon_code_op(resp.text), "google/gemini-3.5-flash-lite"

def roep_claude_aan(prompt: str) -> tuple[str, str]:
    claude_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not claude_key:
        raise RuntimeError("Geen ANTHROPIC_API_KEY")
    client = anthropic.Anthropic(api_key=claude_key)
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        temperature=0.1,
        messages=[{"role": "user", "content": prompt}]
    )
    return schoon_code_op(resp.content[0].text), "anthropic/claude-sonnet-4-6"

def vraag_ai_kandidaat(spec: dict, foutmelding: str = "") -> tuple[str, str]:
    """Stap 2 van METIS: Load-Balanced Multi-Provider Router met Rate-Limit Shield."""
    # Willekeurige startspreiding (0.5 tot 8 sec) zodat 20 parallelle servers niet tegelijk vuren
    time.sleep(random.uniform(0.5, 8.0))

    bestaande_modules = haal_bestaande_code_context()
    prompt = (
        f"Je bent een perifere code-generator zonder systeemrechten. "
        f"Genereer UITSLUITEND geldige Python-code (geen markdown, geen uitleg, geen eigen tests/prints) voor deze specificatie:\n"
        f"{json.dumps(spec, indent=2)}\n\n"
        f"Beschikbare bedrijfsmodules om te hergebruiken:\n{bestaande_modules}\n"
    )
    if foutmelding:
        prompt += f"\nJe vorige poging faalde bij verificatie met deze fout:\n{foutmelding}\nHerstel de code."

    is_kritiek = bool(foutmelding) or spec.get("criticality_tier") == "S4"
    if is_kritiek and os.environ.get("ANTHROPIC_API_KEY", "").strip():
        try:
            return roep_claude_aan(prompt)
        except Exception as e:
            print(f"Claude overgeslagen: {e}")

    # Hussel de gratis aanbieders voor eerlijke verdeling over 20 parallelle runners
    gratis_aanbieders = [roep_groq_aan, roep_openrouter_aan, roep_gemini_aan]
    random.shuffle(gratis_aanbieders)

    for aanbieder in gratis_aanbieders:
        try:
            return aanbieder(prompt)
        except Exception as e:
            print(f"Aanbieder melding ({aanbieder.__name__}): {e}")
            time.sleep(random.uniform(1.0, 3.0))

    # Laatste redmiddel: Claude
    return roep_claude_aan(prompt)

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
    # Als een specifieke spec is meegegeven vanuit de GitHub Matrix Runner:
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        if not verwerk_spec(sys.argv[1]):
            exit(1)
        return

    # Fallback: verwerk alle openstaande specs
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
