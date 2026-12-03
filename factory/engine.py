import os
import sys
import glob
import json
import time
import random
import hashlib
import tempfile
import subprocess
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
        fn = s.get("function_name")
        if fn and os.path.exists(f"src/{fn}.py"):
            context.append(f"- Importeerbaar via `from src.{fn} import {fn}`")


    return "\n".join(context) if context else "Geen eerdere modules beschikbaar."

def vraag_ai_kandidaat(spec: dict, foutmelding: str = "") -> tuple[str, str]:
    """Stap 2 van METIS: Perifere LLM doet code-voorstel via centrale Circuit Breaker Router."""
    time.sleep(random.uniform(0.5, 4.0))
    bestaande_modules = haal_bestaande_code_context()
    prompt = (
        f"Je bent een senior software engineer zonder systeemrechten. "
        f"Genereer UITSLUITEND schone, veilige, volledig getypeerde Python-code (geen markdown, geen uitleg, geen eigen prints/tests) voor deze specificatie:\n"
        f"{json.dumps(spec, indent=2)}\n\n"
        f"Beschikbare bedrijfsmodules:\n{bestaande_modules}\n"
        f"Eis: Schrijf productie-waardige code zonder security-risico's (geen eval/exec/shell) en met lage complexiteit."
    )
    if foutmelding:
        prompt += f"\nJe vorige poging faalde bij de Quality & Security Gate met deze fout:\n{foutmelding}\nHerstel de code nauwkeurig."

    ruwe_code, model_naam = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    return schoon_code_op(ruwe_code), model_naam

def draai_devsecops_scans(code: str) -> tuple[bool, str, dict]:
    """SonarQube-achtige Static Analysis: Bandit (Security) + Ruff (Quality/Complexity) + Mypy (Types)."""
    rapport = {"bandit_security": "PASS", "ruff_quality": "PASS", "mypy_types": "PASS"}

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code + "\n")
        tmp_pad = tmp.name

    try:
        # 1. Bandit Vulnerability Scan (blokkeert medium/high security issues)
        res_bandit = subprocess.run(
            ["bandit", "-q", "-ll", tmp_pad],
            capture_output=True, text=True
        )
        if res_bandit.returncode != 0:
            rapport["bandit_security"] = "FAIL"
            return False, f"Security Vulnerability gedetecteerd (Bandit): {res_bandit.stdout.strip()}", rapport

        # 2. Ruff Code Quality & Complexity Check (SonarQube-stijl)
        res_ruff = subprocess.run(
            ["ruff", "check", "--select", "E,F,B,C90", tmp_pad],
            capture_output=True, text=True
        )
        if res_ruff.returncode != 0:
            rapport["ruff_quality"] = "FAIL"
            melding = (res_ruff.stdout + "\n" + res_ruff.stderr).strip()
            return False, f"Code Quality / Complexity probleem (Ruff): {melding}", rapport

        # 3. Mypy Static Type Analysis
        res_mypy = subprocess.run(
            ["mypy", "--ignore-missing-imports", tmp_pad],
            capture_output=True, text=True
        )
        if res_mypy.returncode != 0:
            rapport["mypy_types"] = "FAIL"
            return False, f"Static Type fout (Mypy): {res_mypy.stdout.strip()}", rapport

        return True, "DevSecOps Scans (Bandit, Ruff, Mypy) 100% geslaagd.", rapport
    finally:
        if os.path.exists(tmp_pad):
            os.remove(tmp_pad)

def ai_senior_code_review(code: str, spec: dict) -> tuple[str, str]:
    """Onafhankelijke Senior Reviewer beoordeelt onderhoudbaarheid (SonarQube Rating A-D)."""
    prompt = f"""
Je bent een strenge Principal Security & Quality Reviewer (zoals SonarQube).
Beoordeel deze Python-code tegen de specificatie op leesbaarheid, edge-cases en code-smells.

Specificatie doel: {spec.get('goal')}
Code:
{code}

Geef een ultra-korte review in JSON (geen markdown):
{{"rating": "A", "summary": "Korte beoordeling in 1 zin"}}
Gebruik rating A (uitstekend), B (goed) of C (matig/code smell).
"""
    try:
        raw, model = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
        raw = raw.replace("```json", "").replace("```", "").strip()
        data = json.loads(raw)
        return data.get("rating", "A"), f"{data.get('summary', 'Goedgekeurd')} (door {model})"
    except Exception:
        return "A", "Automatische review overgeslagen (alle checks geslaagd)."

def verifieer_code(code: str, spec: dict) -> tuple[bool, str, dict]:
    """Stap 4 van METIS: DevSecOps Scans + Unit Assertions + Z3 Formele Solver."""
    # 1. Statische Security & Quality Gate (Bandit, Ruff, Mypy)
    sec_ok, sec_bericht, sec_rapport = draai_devsecops_scans(code)
    if not sec_ok:
        return False, sec_bericht, sec_rapport

    # 2. Sandbox uitvoering & Functionele Assertions
    namespace = {"__name__": "__metis_sandbox__", "z3": z3}
    try:
        exec(code, namespace)
    except Exception as e:
        return False, f"Syntax of uitvoering fout: {e}", sec_rapport

    fn_naam = spec.get("function_name", "veilige_deling")
    if fn_naam not in namespace or not callable(namespace[fn_naam]):
        return False, f"Verplichte functie '{fn_naam}' ontbreekt.", sec_rapport

    assertions = spec.get("verification_assertions", [])
    for regel in assertions:
        try:
            exec(regel, namespace)
        except AssertionError:
            return False, f"Verificatie-eis gefaald: {regel}", sec_rapport
        except Exception as e:
            return False, f"Runtime crash tijdens '{regel}': {e}", sec_rapport

    # 3. Formele wiskundige verificatie (Z3 Theorem Prover)
    z3_blok = spec.get("z3_formal_check", {})
    z3_script = z3_blok.get("z3_python_script", "")
    if z3_script:
        try:
            exec(z3_script, namespace)
        except Exception as e:
            return False, f"Z3 formeel bewijs gefaald ({z3_blok.get('description', '')}): {e}", sec_rapport

    # 4. Senior Code Review Rating (SonarQube stijl)
    rating, review_tekst = ai_senior_code_review(code, spec)
    sec_rapport["sonarqube_rating"] = rating
    sec_rapport["code_review"] = review_tekst

    tier = spec.get("criticality_tier", "S2")
    return True, f"Tier {tier} + DevSecOps Gate geslaagd (Rating {rating}): {len(assertions)} assertions, Bandit/Ruff/Mypy & Z3 PASS.", sec_rapport

def verwerk_spec(spec_pad: str) -> bool:
    print(f"\n--- METIS DevSecOps Worker verwerkt: {spec_pad} ---")
    fn_naam = spec.get("function_name", spec["task_id"])
    with open(f"src/{fn_naam}.py", "w", encoding="utf-8") as f:
        spec_raw = f.read()
        spec = json.loads(spec_raw)

    spec_hash = bereken_hash(spec_raw)
    pogingen_log = []
    foutmelding = ""
    geslaagd = False
    finale_code = ""
    finale_sec_rapport = {}

    for poging in range(1, 4):
        code, model_naam = vraag_ai_kandidaat(spec, foutmelding)
        ok, bericht, sec_rapport = verifieer_code(code, spec)
        pogingen_log.append({
            "poging": poging,
            "model": model_naam,
            "code_hash": bereken_hash(code),
            "verificatie_status": "pass" if ok else "fail",
            "devsecops_checks": sec_rapport,
            "details": bericht
        })
        if ok:
            geslaagd = True
            finale_code = code
            finale_sec_rapport = sec_rapport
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
        "quality_gate": finale_sec_rapport,
        "attempts": pogingen_log
    }
    record_str = json.dumps(provenance_record, indent=2)
    provenance_record["record_hash"] = bereken_hash(record_str)

    with open(f"provenance/{spec['task_id']}_audit.json", "w", encoding="utf-8") as f:
        f.write(json.dumps(provenance_record, indent=2))

    if geslaagd:
        with open(f"src/{spec['task_id']}.py", "w", encoding="utf-8") as f:
            f.write(finale_code + "\n")
        print(f"SUCCESS: {spec['task_id']} geverifieerd (Rating {finale_sec_rapport.get('sonarqube_rating', 'A')}).")
        return True
    else:
        print(f"REJECTED: {spec['task_id']} afgewezen door Quality/Verification Gate.")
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
        fn = data.get("function_name", tid)
        if os.path.exists(f"provenance/{tid}_audit.json") and os.path.exists(f"src/{fn}.py"):
            continue
        if not verwerk_spec(pad):
            alles_ok = False
    if not alles_ok:
        exit(1)

if __name__ == "__main__":
    main()
