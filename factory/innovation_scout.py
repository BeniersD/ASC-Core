import os
import sys
import json
import re
import subprocess

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover
from knowledge_graph import bouw_kennisgraaf

def ontdek_nieuwe_kansen():
    bouw_kennisgraaf()
    with open("knowledge/graph.json", "r", encoding="utf-8") as f:
        graaf = json.load(f)

    # Controleer of er niet al een openstaand [PROPOSAL] Issue staat
    open_props = subprocess.run(
        ["gh", "issue", "list", "--state", "open", "--search", "[PROPOSAL]", "--json", "number"],
        capture_output=True, text=True
    )
    if open_props.returncode == 0 and open_props.stdout.strip() not in ("", "[]"):
        print("Er staat al een openstaand [PROPOSAL] te wachten op goedkeuring van de eigenaar.")
        return

    prompt = f"""
Je bent de Chief Innovation Officer & R&D Strategist van ASC-Core (Autonomous Software Company).
Bestudeer de huidige kennisgraaf en gebouwde producten van ons bedrijf:
{json.dumps(graaf, indent=2)}

Bedenk ÉÉN hoogwaardig, innovatief nieuw softwareproduct of wetenschappelijk onderzoek dat voortbouwt op onze bestaande modules en deze slim combineert (bijv. voor de Belgische/Europese markt: energie, fiscaliteit, HR, optimalisatie).

Geef UITSLUITEND geldig JSON terug (geen markdown):
{{
  "proposal_type": "EPIC",
  "title": "Korte pakkende producttitel",
  "business_case": "Waarom dit voortbouwt op onze bestaande IP en directe waarde levert",
  "technical_blueprint": "Concrete beschrijving van de 3 tot 4 nieuwe functies of onderzoeksvragen"
}}
"""
    raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
    voorstel = json.loads(raw)

    issue_titel = f"[PROPOSAL] {voorstel['title']}"
    issue_body = (
        f"### 💡 ASC-Core Autonomous Innovation Proposal\n"
        f"*Voorgesteld door Chief Innovation Agent (`{model_id}`) op basis van `knowledge/graph.json`.*\n\n"
        f"#### 1. Strategische Waarde & Synergie\n{voorstel['business_case']}\n\n"
        f"#### 2. Technisch Blauwdruk-voorstel\n{voorstel['technical_blueprint']}\n\n"
        f"---\n"
        f"*Governance (Human Oversight): Wil je dat `ASC-Core` dit voorstel uitvoert? Verander dan simpelweg `[PROPOSAL]` in de titel naar `[EPIC]` of `[RESEARCH]`!*"
    )

    subprocess.run(["gh", "issue", "create", "--title", issue_titel, "--body", issue_body])
    print(f"SUCCESS: Nieuw innovatievoorstel ingediend: {issue_titel}")

if __name__ == "__main__":
    ontdek_nieuwe_kansen()
