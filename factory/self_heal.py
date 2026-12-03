import os
import sys
import glob
import json
import subprocess

sys.path.insert(0, os.path.dirname(__file__))
from spec_refiner import main as run_spec_auditor

def test_eigen_gereedschap():
    """Controleert of alle scanners (bandit, ruff, mypy) werken voordat de fabriek start."""
    for tool in ["bandit", "ruff", "mypy"]:
        res = subprocess.run([tool, "--version"], capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[Self-Heal Waarschuwing] Tool '{tool}' reageert niet normaal: {res.stderr}")
        else:
            print(f"[Self-Heal OK] {tool}: {res.stdout.strip().splitlines()[0]}")

def ruim_kapotte_bestanden_op():
    """Verwijdert lege/corrupte audit-bestanden en synchroniseert status."""
    for pad in glob.glob("provenance/*_audit.json"):
        try:
            with open(pad, "r", encoding="utf-8") as f:
                inhoud = f.read().strip()
            if not inhoud:
                os.remove(pad)
                print(f"[Self-Heal] Leeg audit-bestand opgeruimd: {pad}")
                continue
            data = json.loads(inhoud)
            tid = data.get("task_id")
            # Als status ADMITTED is maar het .py bestand ontbreekt, herstel dit
            if data.get("release_decision") == "ADMITTED" and not os.path.exists(f"src/{tid}.py"):
                os.remove(pad)
                print(f"[Self-Heal] Ontbrekende code gedetecteerd voor {tid}, audit gereset voor herbouw.")
        except Exception:
            os.remove(pad)
            print(f"[Self-Heal] Corrupt audit-bestand opgeruimd: {pad}")

def main():
    print("=== METIS Autonome Zelf-Diagnose & Herstel ===")
    test_eigen_gereedschap()
    ruim_kapotte_bestanden_op()
    # Laat de Neuro-Symbolic Spec-Auditor direct alle openstaande REJECTED specs herstellen
    run_spec_auditor()
    print("=== Zelf-Diagnose afgerond ===")

if __name__ == "__main__":
    main()

