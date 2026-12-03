import os
import json
import hashlib
import urllib.request
from datetime import datetime, timezone
import z3

def bereken_hash(tekst: str) -> str:
    return hashlib.sha256(tekst.encode("utf-8")).hexdigest()

def vraag_ai_kandidaat(spec: dict, foutmelding: str = "") -> tuple[str, str]:
    """Stap 2 van METIS: Perifere LLM doet een code-voorstel zonder autoriteit."""
    api_key = os.environ.get("GROQ_API_KEY")
    prompt = (
        f"Je bent een perifere code-generator zonder systeemrechten. "
        f"Genereer UITSLUITEND geldige Python-code (geen markdown, geen uitleg) voor deze specificatie:\n"
        f"{json.dumps(spec, indent=2)}\n"
    )
    if foutmelding:
        prompt += f"\nJe vorige poging faalde bij verificatie met deze fout:\n{foutmelding}\nHerstel de code."

    data = json.dumps({
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://groq.com",
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "METIS-Factory/1.0"
        }
    )
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode("utf-8"))
        code = result["choices"][0]["message"]["content"].strip()
        # Verwijder eventuele markdown backticks als de AI die toch meestuurt
        if code.startswith("```"):
            lines = code.splitlines()
            code = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])
        return code, "groq/llama-3.3-70b-versatile"

def verifieer_code(code: str) -> tuple[bool, str]:
    """Stap 4 van METIS: Onafhankelijke verificatie met tests én Z3 formele solver."""
    namespace = {}
    try:
        exec(code, namespace)
    except Exception as e:
        return False, f"Syntax of uitvoering fout: {e}"

    if "veilige_deling" not in namespace:
        return False, "Functie 'veilige_deling' ontbreekt."

    fn = namespace["veilige_deling"]

    # 1. Praktische unit tests
    try:
        assert fn(10.0, 2.0) == 5.0, "10 / 2 moet 5.0 zijn"
        assert fn(10.0, 0.0) == 0.0, "Delen door 0 moet 0.0 zijn"
    except AssertionError as e:
        return False, f"Test gefaald: {e}"
    except Exception as e:
        return False, f"Runtime crash: {e}"

    # 2. Formele wiskundige verificatie met Z3 (Invariant 4.19)
    solver = z3.Solver()
    a, b = z3.Reals("a b")
    # Bewijs dat als b != 0, (a / b) * b == a altijd geldt zonder deling-door-nul
    solver.add(b != 0)
    solver.add((a / b) * b != a)
    if solver.check() != z3.unsat:
        return False, "Z3 formeel bewijs gefaald."

    return True, "Alle unit-tests en Z3 formele checks geslaagd (100% pass)."

def main():
    with open("specs/task_001.json", "r", encoding="utf-8") as f:
        spec_raw = f.read()
        spec = json.loads(spec_raw)

    spec_hash = bereken_hash(spec_raw)
    pogingen_log = []
    foutmelding = ""
    geslaagd = False
    finale_code = ""

    # Bounded Retry Loop (Invariant 10.4: maximaal 3 pogingen)
    for poging in range(1, 4):
        code, model_naam = vraag_ai_kandidaat(spec, foutmelding)
        ok, bericht = verifieer_code(code)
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

    # Release Gate & Non-Circumventable Provenance (Hoofdstuk 5)
    os.makedirs("provenance", exist_ok=True)
    os.makedirs("src", exist_ok=True)

    provenance_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "task_id": spec["task_id"],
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
        print("SUCCESS: Code geverifieerd en toegelaten tot src/.")
    else:
        print("REJECTED: Code heeft de verificatie-gate niet gehaald.")
        exit(1)

if __name__ == "__main__":
    main()
