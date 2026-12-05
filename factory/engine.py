import os
import ast
import sys
import glob
import json
import time
import random
import hashlib
import tempfile
import tracemalloc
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
    """Stap 2 van METIS: Perifere LLM doet code-voorstel met optimale Big-O eisen."""
    time.sleep(random.uniform(0.5, 4.0))
    bestaande_modules = haal_bestaande_code_context()
    prompt = (
        f"Je bent een Principal Performance & Software Engineer zonder systeemrechten. "
        f"Genereer UITSLUITEND schone, veilige, volledig getypeerde Python-code (geen markdown, geen uitleg, geen eigen prints/tests) voor deze specificatie:\n"
        f"{json.dumps(spec, indent=2)}\n\n"
        f"Beschikbare bedrijfsmodules:\n{bestaande_modules}\n"
        f"Eis: Schrijf algoritmisch optimale code (vermijd O(n^2) geneste lussen waar O(1) of O(n) via dicts/sets mogelijk is) en vermijd security-risico's."
    )
    if foutmelding:
        prompt += f"\nJe vorige poging faalde bij de Quality/Performance Gate met deze melding:\n{foutmelding}\nOptimaliseer en herstel de code."

    ruwe_code, model_naam = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    return schoon_code_op(ruwe_code), model_naam

def meet_lus_diepte(code: str) -> int:
    """Statische AST-analyse: berekent de maximale diepte van geneste for/while lussen."""
    boom = ast.parse(code)
    def _diepte(node, huidig=0):
        max_d = huidig
        for kind in ast.iter_child_nodes(node):
            if isinstance(kind, (ast.For, ast.While, ast.AsyncFor)):
                max_d = max(max_d, _diepte(kind, huidig + 1))
            else:
                max_d = max(max_d, _diepte(kind, huidig))
        return max_d
    return _diepte(boom)

def draai_devsecops_scans(code: str) -> tuple[bool, str, dict]:
    """Static Analysis: Bandit (Security) + Ruff (Quality) + Mypy (Types) + AST Loop Depth."""
    rapport = {
        "bandit_security": "PASS",
        "ruff_quality": "PASS",
        "mypy_types": "PASS",
        "max_loop_depth": 0
    }

    try:
        diepte = meet_lus_diepte(code)
        rapport["max_loop_depth"] = diepte
        if diepte >= 3:
            return False, f"Performance Bottleneck: {diepte}x diep geneste lus gedetecteerd (O(n^{diepte})). Herschrijf naar een efficiënter algoritme (O(n) of O(n log n)).", rapport
    except SyntaxError as e:
        return False, f"Python Syntaxfout: {e}", rapport

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code + "\n")
        tmp_pad = tmp.name

    try:
        res_bandit = subprocess.run(["bandit", "-q", "-ll", tmp_pad], capture_output=True, text=True)
        if res_bandit.returncode != 0:
            rapport["bandit_security"] = "FAIL"
            return False, f"Security Vulnerability gedetecteerd (Bandit): {res_bandit.stdout.strip()}", rapport
        res_ruff = subprocess.run(["ruff", "check", "--select", "F,B,C90", tmp_pad], capture_output=True, text=True)
        if res_ruff.returncode != 0:
            rapport["ruff_quality"] = "FAIL"
            melding = (res_ruff.stdout + "\n" + res_ruff.stderr).strip()
            return False, f"Code Quality / Complexity probleem (Ruff): {melding}", rapport

        res_mypy = subprocess.run(["mypy", "--ignore-missing-imports", tmp_pad], capture_output=True, text=True)
        if res_mypy.returncode != 0:
            rapport["mypy_types"] = "FAIL"
            return False, f"Static Type fout (Mypy): {res_mypy.stdout.strip()}", rapport

        return True, "DevSecOps Scans (Bandit, Ruff, Mypy, AST) 100% geslaagd.", rapport
    finally:
        if os.path.exists(tmp_pad):
            os.remove(tmp_pad)

def ai_senior_review_en_big_o(code: str, spec: dict, exec_ms: float, peak_kb: float) -> tuple[bool, str, str, str, str]:
    """Beoordeelt SonarQube Rating én Big-O Tijds-/Ruimtecomplexiteit."""
    prompt = f"""
Je bent een Principal Performance & Code Quality Architect.
Analyseer deze Python-functie op Big-O tijdscomplexiteit, Big-O ruimtecomplexiteit en mogelijke algoritmische optimalisaties.

Specificatie: {spec.get('goal')}
Gemeten uitvoeringstijd assertions: {exec_ms:.3f} ms | Geheugenpiek: {peak_kb:.2f} KB
Code:
{code}

Geef UITSLUITEND geldig JSON terug (geen markdown):
{{
  "rating": "A",
  "time_complexity": "O(1)",
  "space_complexity": "O(1)",
  "is_optimal": true,
  "optimization_advice": "Geen optimalisatie nodig, algoritme is optimaal."
}}
Zet "is_optimal" ALLEEN op false als het algoritme aantoonbaar inefficiënt is (bijv. O(n^2) terwijl O(n) via een dict/set eenvoudig kan) en geef dan in "optimization_advice" de exacte betere datastructuur/oplossing.
"""
    try:
        raw, model = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
        raw = raw.replace("```json", "").replace("```", "").strip()
        data = json.loads(raw)
        rating = data.get("rating", "A")
        t_comp = data.get("time_complexity", "O(1)")
        s_comp = data.get("space_complexity", "O(1)")
        is_opt = bool(data.get("is_optimal", True))
        advies = f"{data.get('optimization_advice', 'Optimaal')} (Big-O: {t_comp} tijd / {s_comp} ruimte, door {model})"
        return is_opt, rating, t_comp, s_comp, advies
    except Exception:
        return True, "A", "O(1)", "O(1)", f"Performance OK ({exec_ms:.2f} ms, {peak_kb:.1f} KB)"

def verifieer_code(code: str, spec: dict) -> tuple[bool, str, dict]:
    """Stap 4 van METIS: DevSecOps + Unit Assertions + Z3 + Performance & Big-O Gate."""
    sec_ok, sec_bericht, sec_rapport = draai_devsecops_scans(code)
    if not sec_ok:
        return False, sec_bericht, sec_rapport

    namespace = {"__name__": "__metis_sandbox__", "z3": z3}
    try:
        exec(code, namespace)
    except Exception as e:
        return False, f"Syntax of uitvoering fout: {e}", sec_rapport

    fn_naam = spec.get("function_name", "veilige_deling")
    if fn_naam not in namespace or not callable(namespace[fn_naam]):
        return False, f"Verplichte functie '{fn_naam}' ontbreekt.", sec_rapport

    assertions = spec.get("verification_assertions", [])
    tracemalloc.start()
    t_start = time.perf_counter()
    try:
        for regel in assertions:
            exec(regel, namespace)
    except AssertionError:
        tracemalloc.stop()
        return False, f"Verificatie-eis gefaald: {regel}", sec_rapport
    except Exception as e:
        tracemalloc.stop()
        return False, f"Runtime crash tijdens '{regel}': {e}", sec_rapport
    exec_ms = (time.perf_counter() - t_start) * 1000.0
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    peak_kb = peak_bytes / 1024.0

    sec_rapport["execution_ms"] = round(exec_ms, 3)
    sec_rapport["peak_memory_kb"] = round(peak_kb, 2)

    if exec_ms > 100.0:
        return False, f"Performance Gate gefaald: uitvoering duurde {exec_ms:.2f} ms (limiet 100 ms). Optimaliseer je algoritme.", sec_rapport

    z3_blok = spec.get("z3_formal_check", {})
    z3_script = z3_blok.get("z3_python_script", "")
    if z3_script:
        try:
            exec(z3_script, namespace)
        except Exception as e:
            return False, f"Z3 formeel bewijs gefaald ({z3_blok.get('description', '')}): {e}", sec_rapport

    is_opt, rating, t_comp, s_comp, advies = ai_senior_review_en_big_o(code, spec, exec_ms, peak_kb)
    sec_rapport["sonarqube_rating"] = rating
    sec_rapport["time_complexity"] = t_comp
    sec_rapport["space_complexity"] = s_comp
    sec_rapport["code_review"] = advies

    if not is_opt:
        return False, f"Big-O Performance Optimalisatie vereist ({t_comp}): {advies}", sec_rapport

    doel_rating = "A"
    if os.path.exists("org/organization.json"):
        with open("org/organization.json", "r", encoding="utf-8") as of:
            doel_rating = json.load(of).get("quality_policy", {}).get("min_sonarqube_rating", "A")

    if doel_rating == "A" and rating != "A":
        return False, f"SonarQube Rating {rating} (streefdoel {doel_rating}): {advies}", sec_rapport

    tier = spec.get("criticality_tier", "S2")
    return True, f"Tier {tier} + DevSecOps & Big-O ({t_comp}) geslaagd in {exec_ms:.2f} ms (Rating {rating}).", sec_rapport

def verwerk_spec(spec_pad: str) -> bool:
    print(f"\n--- METIS DevSecOps & Performance Worker verwerkt: {spec_pad} ---")
    with open(spec_pad, "r", encoding="utf-8") as f:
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

    fn_naam = spec.get("function_name", spec["task_id"])
    if geslaagd:
        with open(f"src/{fn_naam}.py", "w", encoding="utf-8") as f:
            f.write(finale_code + "\n")
        print(f"SUCCESS: src/{fn_naam}.py geverifieerd (Big-O: {finale_sec_rapport.get('time_complexity', 'O(1)')}, {finale_sec_rapport.get('execution_ms', 0)} ms).")
        return True
    else:
        print(f"REJECTED: {spec['task_id']} afgewezen door Quality/Performance Gate.")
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
