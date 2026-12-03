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
            # Als een taak nog op REJECTED staat met een oude v1.1/v1.2 poging zonder Python-verificatie, geef 1 nieuwe kans
            if data.get("release_decision") == "REJECTED":
                spec_pad = f"specs/{tid}.json"
                if os.path.exists(spec_pad):
                    with open(spec_pad, "r", encoding="utf-8") as sf:
                        s_data = json.load(sf)
                    if str(s_data.get("version")) == "1.1" and "quality_gate" not in data:
                        s_data["version"] = "1.0"
                        with open(spec_pad, "w", encoding="utf-8") as sf:
                            json.dump(s_data, sf, indent=2)
                        os.remove(pad)
                        print(f"[Self-Heal] Oude v1.1 spec voor {tid} gereset voor Neuro-Symbolic audit.")

def main():
    print("=== METIS Autonome Zelf-Diagnose & Herstel ===")
    test_eigen_gereedschap()
    ruim_kapotte_bestanden_op()
    # Laat de Neuro-Symbolic Spec-Auditor direct alle openstaande REJECTED specs herstellen
    run_spec_auditor()
    print("=== Zelf-Diagnose afgerond ===")

if __name__ == "__main__":
    main()

