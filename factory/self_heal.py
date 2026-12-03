import os
import sys
import glob
import json
import shutil
import subprocess

sys.path.insert(0, os.path.dirname(__file__))
from spec_refiner import main as run_spec_auditor

def test_eigen_gereedschap():
    for tool in ["bandit", "ruff", "mypy"]:
        res = subprocess.run([tool, "--version"], capture_output=True, text=True)
        if res.returncode == 0:
            print(f"[Self-Heal OK] {tool}: {res.stdout.strip().splitlines()[0]}")

def migreer_naar_schone_bestandsnamen():
    """Hernoemt oude src/issue_*.py bestanden naar nette src/<functienaam>.py bestanden."""
    for spec_pad in sorted(glob.glob("specs/*.json")):
        with open(spec_pad, "r", encoding="utf-8") as f:
            s = json.load(f)
        tid = s.get("task_id")
        fn = s.get("function_name")
        oud_pad = f"src/{tid}.py"
        nieuw_pad = f"src/{fn}.py"
        if tid and fn and fn.isidentifier() and os.path.exists(oud_pad):
            if not os.path.exists(nieuw_pad):
                shutil.move(oud_pad, nieuw_pad)
                print(f"[Self-Heal Migratie] {oud_pad} -> {nieuw_pad}")
            else:
                os.remove(oud_pad)

def ruim_kapotte_bestanden_op():
    for pad in glob.glob("provenance/*_audit.json"):
        try:
            with open(pad, "r", encoding="utf-8") as f:
                inhoud = f.read().strip()
            if not inhoud:
                os.remove(pad)
                continue
            data = json.loads(inhoud)
            tid = data.get("task_id")
            spec_pad = f"specs/{tid}.json"
            fn = tid
            if os.path.exists(spec_pad):
                with open(spec_pad, "r", encoding="utf-8") as sf:
                    fn = json.load(sf).get("function_name", tid)
            if data.get("release_decision") == "ADMITTED" and not os.path.exists(f"src/{fn}.py"):
                os.remove(pad)
                print(f"[Self-Heal] Ontbrekende code gedetecteerd voor {fn}, audit gereset.")
        except Exception:
            os.remove(pad)

def main():
    print("=== METIS Autonome Zelf-Diagnose & Herstel ===")
    test_eigen_gereedschap()
    migreer_naar_schone_bestandsnamen()
    ruim_kapotte_bestanden_op()
    run_spec_auditor()
    print("=== Zelf-Diagnose afgerond ===")

if __name__ == "__main__":
    main()
