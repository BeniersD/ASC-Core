import os
import sys
import json
import re
import hashlib
import subprocess
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover
from architect import vraag_ai_spec

def voer_wetenschappelijk_onderzoek_uit(issue_num: str, titel: str, beschrijving: str) -> dict:
    prompt = f"""
Je bent de Principal Scientific Researcher & R&D Lead van ASC-Core (Autonomous Software Company).
Voer een diepgaande, reproduceerbare wetenschappelijke & technische analyse uit voor dit onderzoeks-issue:

Research Issue #{issue_num}: {titel}
Onderzoeksvraag: {beschrijving}

Lever een gestructureerd onderzoek en vertaal de bevindingen naar 2 tot 4 concrete, onafhankelijke Python-modules die deze wetenschap in de praktijk brengen.

Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg) met deze exacte structuur:
{{
  "research_title": "Officiële onderzoekstitel",
  "executive_summary": "Heldere wetenschappelijke samenvatting van het probleem en de oplossing",
  "mathematical_models": [
    "Formule 1 met uitleg van variabelen en eenheden",
    "Formule 2 met randvoorwaarden"
  ],
  "verifiable_references": [
    "Standaard / Wetgeving / Wetenschappelijke bron 1 (met jaartal/instantie)",
    "Standaard / Wetenschappelijke bron 2"
  ],
  "algorithmic_complexity_target": "Bijv. O(n) tijd, O(1) geheugen",
  "proposed_software_tasks": [
    {{
      "title": "Korte taaktitel voor R&D implementatie",
      "description": "Exacte omschrijving van de Python-functie inclusief parameters, type-hints, retourwaarde en randgevallen."
    }}
  ]
}}
"""
    raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
    data = json.loads(raw)
    data["_research_model"] = model_id
    return data

def main():
    issue_num = os.environ.get("ISSUE_NUMBER", "0")
    titel = os.environ.get("ISSUE_TITLE", "")
    body = os.environ.get("ISSUE_BODY", "")

    print(f"=== ASC-Core Scientific Research Agent start onderzoek #{issue_num} ===")
    onderzoek = voer_wetenschappelijk_onderzoek_uit(issue_num, titel, body)
    model_id = onderzoek.get("_research_model", "AI-Researcher")

    os.makedirs("research", exist_ok=True)
    os.makedirs("specs", exist_ok=True)

    # 1. Schrijf verifieerbaar wetenschappelijk onderzoeksrapport in research/
    rapport_pad = f"research/research_{issue_num}.md"
    tijdstip = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    formules_md = "\n".join(f"- {f}" for f in onderzoek.get("mathematical_models", []))
    bronnen_md = "\n".join(f"- {b}" for b in onderzoek.get("verifiable_references", []))

    rapport_tekst = (
        f"# 🔬 ASC-Core Scientific Research Report #{issue_num}\n\n"
        f"**Titel:** {onderzoek.get('research_title', titel)}  \n"
        f"**Datum:** {tijdstip}  \n"
        f"**Research Agent Model:** `{model_id}`  \n"
        f"**Doelcomplexiteit:** `{onderzoek.get('algorithmic_complexity_target', 'O(n)')}`\n\n"
        f"## 1. Managementsamenvatting\n{onderzoek.get('executive_summary', '')}\n\n"
        f"## 2. Wiskundige Modellen & Invarianten\n{formules_md}\n\n"
        f"## 3. Verifieerbare Bronnen & Standaarden\n{bronnen_md}\n"
    )
    rapport_hash = hashlib.sha256(rapport_tekst.encode("utf-8")).hexdigest()
    rapport_tekst += f"\n---\n*SHA-256 Research Provenance Hash: `{rapport_hash}`*\n"

    with open(rapport_pad, "w", encoding="utf-8") as f:
        f.write(rapport_tekst)

    # 2. Vertaal onderzoeksresultaten direct naar sub-Issues + bevroren software-specs
    taken = onderzoek.get("proposed_software_tasks", [])[:6]
    aangemaakt = []
    for idx, taak in enumerate(taken, start=1):
        sub_titel = f"[Research #{issue_num} - R&D {idx}] {taak['title']}"
        sub_body = f"Gebaseerd op wetenschappelijk onderzoek `{rapport_pad}`.\n\n{taak['description']}"
        res = subprocess.run(
            ["gh", "issue", "create", "--title", sub_titel, "--body", sub_body],
            capture_output=True, text=True
        )
        if res.returncode == 0:
            sub_num = res.stdout.strip().rstrip("/").split("/")[-1]
            aangemaakt.append(f"- #{sub_num} — **{taak['title']}**")
            try:
                spec = vraag_ai_spec(sub_num, sub_titel, sub_body)
                with open(f"specs/issue_{sub_num}.json", "w", encoding="utf-8") as sf:
                    json.dump(spec, sf, indent=2)
            except Exception as e:
                print(f"Waarschuwing bij spec voor #{sub_num}: {e}")

    # 3. Rapporteer op het Research Issue en zet klaar voor de software-fabriek
    commentaar = (
        f"### 🔬 ASC-Core Scientific Research Afgerond\n\n"
        f"* **Onderzoeksdossier:** `{rapport_pad}`\n"
        f"* **Provenance Hash:** `{rapport_hash}`\n"
        f"* **R&D Software-taken gestart ({len(aangemaakt)}):**\n\n"
        + "\n".join(aangemaakt)
    )
    subprocess.run(["gh", "issue", "comment", issue_num, "--body", commentaar])
    subprocess.run(["gh", "issue", "close", issue_num])
    print(f"SUCCESS: Onderzoek #{issue_num} afgerond en {len(aangemaakt)} R&D taken gestart.")

if __name__ == "__main__":
    main()
