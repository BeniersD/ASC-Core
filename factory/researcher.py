import os
import sys
import json
import re
import hashlib
import subprocess
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

def voer_wetenschappelijk_onderzoek_uit(issue_num: str, titel: str, beschrijving: str) -> dict:
    kennis_context = ""
    if os.path.exists("knowledge/graph.json"):
        with open("knowledge/graph.json", "r", encoding="utf-8") as kf:
            kennis_context = kf.read()[:3000]

    prompt = f"""
Je bent de ASC-Core Principal R&D Scientist.
Voer een diepgaande wetenschappelijke en wiskundige analyse uit voor dit R&D-vraagstuk:

Onderzoeksvraag (#{issue_num}): {titel}
Context: {beschrijving}

Bestaande bedrijfs-IP (knowledge/graph.json):
{kennis_context}

Opdracht:
1. Schrijf een grondig wetenschappelijk onderzoeksrapport in Markdown (inclusief wiskundige formules, randvoorwaarden, Big-O complexiteitsanalyse en bronverwijzingen).
2. Vertaal deze wetenschappelijke bevindingen naar een concreet implementatieplan (een EPIC) van 3 tot 5 modulaire Python-functies die direct gebouwd en wiskundig geverifieerd kunnen worden.

Geef UITSLUITEND geldig JSON terug (geen markdown fences) met exact deze velden:
{{
  "research_title": "Officiële wetenschappelijke titel",
  "markdown_report": "# Wetenschappelijke Titel\\n\\n## 1. Theoretisch Kader... (escapes voor newlines als \\n)",
  "epic_title": "Korte productnaam (max 60 tekens, GEEN 'EPIC-' prefix, GEEN nummer)",
  "epic_instructions": "Gedetailleerde technische specificatie voor de Epic Splitter met alle exacte formules, functienamen, parameters, retourtypes en randgevallen"
}}
"""
    for poging in range(1, 4):
        try:
            raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            data = json.loads(raw, strict=False)
            data["_model"] = model_id
            return data
        except Exception as e:
            print(f"[Research Poging {poging}] JSON retry: {e}")
    raise RuntimeError("Kon geen geldig R&D-rapport genereren na 3 pogingen.")

def main():
    issue_num = os.environ.get("ISSUE_NUMBER", "0")
    titel = os.environ.get("ISSUE_TITLE", "").replace("[RESEARCH]", "").strip()
    body = os.environ.get("ISSUE_BODY", "")

    print(f"=== ASC-Core Scientific R&D start onderzoek #{issue_num}: {titel} ===")
    res = voer_wetenschappelijk_onderzoek_uit(issue_num, titel, body)

    # 1. Sla het wetenschappelijke dossier op in research/
    os.makedirs("research", exist_ok=True)
    dossier_pad = f"research/research_{issue_num}.md"
    rapport_md = res["markdown_report"]
    dossier_hash = hashlib.sha256(rapport_md.encode("utf-8")).hexdigest()

    volledig_dossier = (
        f"{rapport_md}\n\n"
        f"---\n"
        f"**ASC-Core Provenance:** Gegenereerd door `{res['_model']}` op `{datetime.now(timezone.utc).isoformat()}` | SHA-256: `{dossier_hash}`\n"
    )
    with open(dossier_pad, "w", encoding="utf-8") as f:
        f.write(volledig_dossier)

    # 2. Check of dit onderzoek was aangevraagd vanuit een bestaand [EPIC] (Bottom-Up Netwerk!)
    origin_match = re.search(r"<!-- ORIGIN_EPIC:(\d+) -->", body)
    if origin_match:
        origin_epic_num = origin_match.group(1)
        view_res = subprocess.run(["gh", "issue", "view", origin_epic_num, "--json", "body"], capture_output=True, text=True)
        oude_body = json.loads(view_res.stdout).get("body", "") if view_res.returncode == 0 else ""
        nieuwe_body = (
            f"{oude_body}\n\n---\n"
            f"### [WETENSCHAPPELIJK ONDERBOUWD] R&D Dossier #{issue_num} (`{dossier_pad}`)\n"
            f"{res['epic_instructions']}\n"
        )
        subprocess.run(["gh", "issue", "edit", origin_epic_num, "--body", nieuwe_body], check=True)
        subprocess.run(["gh", "issue", "comment", origin_epic_num, "--body", f"### ✅ Wetenschappelijk Onderzoek Voltooid (R&D #{issue_num})\nDe wiskundige modellen uit `{dossier_pad}` zijn toegevoegd aan dit Epic. De softwarefabriek hervat nu direct de bouw!"])
        epic_ref = f"Epic #{origin_epic_num} (verrijkt & hervat)"
    else:
        # Check of er al een epic bestaat met titel-overlap
        epics: list[dict] = []
        existing_epics = subprocess.run(
            ["gh", "issue", "list", "--state", "open", "--search", "[EPIC]", "--json", "number,title"],
            capture_output=True, text=True
        )
        if existing_epics.returncode == 0 and existing_epics.stdout.strip():
            try:
                epics = json.loads(existing_epics.stdout)
            except json.JSONDecodeError:
                epics = []

        proposed_key = res['epic_title'].lower()[:15]
        matched = None
        for e in epics:
            if proposed_key in e['title'].lower():
                matched = e
                break

        if matched:
            subprocess.run(
                ["gh", "issue", "comment", str(matched['number']), "--body",
                 f"### R&D #{issue_num} verrijkt dit epic\n\n{res['epic_instructions']}"],
                check=True,
            )
            epic_ref = f"Epic #{matched['number']} (verrijkt)"
        else:
            epic_titel = f"[EPIC] {res['epic_title']} (R&D #{issue_num})"
            epic_body = (
                f"### 🔬 Wetenschappelijk Gefundeerde Implementatie-opdracht\n"
                f"*Automatisch gegenereerd vanuit R&D Dossier [`{dossier_pad}`](../blob/main/{dossier_pad}) (`SHA-256: {dossier_hash[:16]}...`).*\n\n"
                f"#### Technische Instructies & Wiskundige Formules\n"
                f"{res['epic_instructions']}\n"
            )
            subprocess.run(["gh", "issue", "create", "--title", epic_titel, "--body", epic_body], check=True)
            epic_ref = epic_titel

    # 3. Rapporteer en sluit het oorspronkelijke [RESEARCH] Issue
    subprocess.run([
        "gh", "issue", "comment", issue_num, "--body",
        f"### ✅ Wetenschappelijk Onderzoek Afgerond & Doorgezet naar Productie\n\n"
        f"* **Onderzoeksdossier:** `{dossier_pad}`\n"
        f"* **Vervolgopdracht aangemaakt:** `{epic_ref}`\n"
        f"* **Provenance Hash:** `{dossier_hash}`"
    ])
    subprocess.run(["gh", "issue", "close", issue_num])
    print(f"SUCCESS: R&D afgerond ({dossier_pad}) en doorgestuurd ({epic_ref})!")

if __name__ == "__main__":
    main()
