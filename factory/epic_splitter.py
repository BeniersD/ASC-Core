import os
import sys
import json
import re
import subprocess

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover
from architect import vraag_ai_spec

def splits_epic_in_taken(titel: str, beschrijving: str) -> list[dict]:
    prompt = f"""
Je bent de METIS Hoofd-Architect (System & Domain Planner).
Splits het volgende grote project-idee (Epic) op in minimaal 3 en maximaal 12 losse, onafhankelijke Python-functietaken (deeltaken) zodat parallelle developers ze tegelijk kunnen bouwen zonder elkaar in de weg te zitten.

Epic Titel: {titel}
Epic Beschrijving: {beschrijving}

Geef UITSLUITEND een geldige JSON-lijst terug (geen markdown, geen uitleg) met deze exacte structuur:
[
  {{
    "title": "Korte duidelijke taaktitel",
    "description": "Exacte omschrijving van de gewenste Python-functie, inclusief exacte functienaam, parameters, type-hints, retourwaarde en randgevallen."
  }}
]
Zorg dat elke deeltaak één heldere, op zichzelf staande Python-functie beschrijft.
"""
    raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
    print(f"Epic opgesplitst door: {model_id}")
    return json.loads(raw)

def main():
    epic_num = os.environ.get("ISSUE_NUMBER", "0")
    titel = os.environ.get("ISSUE_TITLE", "")
    body = os.environ.get("ISSUE_BODY", "")

    os.makedirs("specs", exist_ok=True)

    bestaande_check = subprocess.run(
        ["gh", "issue", "list", "--state", "open", "--search", "Deeltaak", "--json", "number,title,body"],
        capture_output=True, text=True
    )
    bestaande_sub_issues = json.loads(bestaande_check.stdout) if bestaande_check.returncode == 0 and bestaande_check.stdout.strip() else []

    if bestaande_sub_issues:
        print(f"Bestaande {len(bestaande_sub_issues)} sub-issues gevonden, bevries nu hun specs...")
        for sub in bestaande_sub_issues:
            sub_num = str(sub["number"])
            spec_pad = f"specs/issue_{sub_num}.json"
            if not os.path.exists(spec_pad):
                try:
                    spec = vraag_ai_spec(sub_num, sub["title"], sub["body"])
                    with open(spec_pad, "w", encoding="utf-8") as f:
                        json.dump(spec, f, indent=2)
                    print(f"Spec opgeslagen: {spec_pad}")
                except Exception as e:
                    print(f"Fout bij spec #{sub_num}: {e}")
        return

    taken = splits_epic_in_taken(titel, body)[:20]
    aangemaakte_issues = []

    for idx, taak in enumerate(taken, start=1):
        sub_titel = f"[Epic #{epic_num} - Deeltaak {idx}] {taak['title']}"
        sub_body = f"Onderdeel van Epic #{epic_num}.\n\n{taak['description']}"
        res = subprocess.run(
            ["gh", "issue", "create", "--title", sub_titel, "--body", sub_body],
            capture_output=True, text=True
        )
        if res.returncode == 0:
            url = res.stdout.strip()
            sub_num = url.rstrip("/").split("/")[-1]
            aangemaakte_issues.append(f"- #{sub_num} — **{taak['title']}**")

            try:
                spec = vraag_ai_spec(sub_num, sub_titel, sub_body)
                with open(f"specs/issue_{sub_num}.json", "w", encoding="utf-8") as f:
                    json.dump(spec, f, indent=2)
            except Exception as e:
                print(f"Waarschuwing bij spec voor #{sub_num}: {e}")

    overzicht = (
        f"### 🏗️ METIS Hoofd-Architect: Epic opgesplitst in {len(aangemaakte_issues)} parallelle deeltaken\n\n"
        f"Alle specificaties zijn bevroren in `specs/` en de **20-Parallelle Matrix Fabriek** is gestart:\n\n"
        + "\n".join(aangemaakte_issues)
    )
    subprocess.run(["gh", "issue", "comment", epic_num, "--body", overzicht])
    subprocess.run(["gh", "issue", "close", epic_num])
    print(f"SUCCESS: {len(aangemaakte_issues)} sub-issues & specs aangemaakt voor Epic #{epic_num}.")

if __name__ == "__main__":
    main()
