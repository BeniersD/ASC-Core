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
Je bent de ASC-Core Hoofd-Architect (System & Domain Planner).
Splits het volgende grote project-idee (Epic) op in minimaal 3 en maximaal 8 losse, onafhankelijke Python-functietaken (deeltaken) zodat parallelle developers ze tegelijk kunnen bouwen zonder elkaar in de weg te zitten.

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
    for poging in range(1, 4):
        try:
            raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            print(f"Epic opgesplitst door: {model_id}")
            return json.loads(raw, strict=False)
        except Exception as e:
            print(f"[Epic Splitter Poging {poging}] JSON retry: {e}")
    raise RuntimeError("Kon Epic niet splitsen in geldige JSON na 3 pogingen.")

def main():
    epic_num = os.environ.get("ISSUE_NUMBER", "0")
    titel = os.environ.get("ISSUE_TITLE", "")
    body = os.environ.get("ISSUE_BODY", "")

    # 1. Bidirectioneel Netwerk: Heeft dit [EPIC] eerst diepgaand wetenschappelijk onderzoek nodig?
    if "(R&D #" not in titel and "[WETENSCHAPPELIJK ONDERBOUWD]" not in body:
        triage_prompt = f"""
Je bent de ASC-Core Chief Architect. Beoordeel of dit [EPIC] complexe wiskundige modellen, optimalisatie-algoritmen, wetenschappelijke formules of gespecialiseerde domeinregels vereist die eerst door onze R&D-afdeling moeten worden uitgezocht voordat developers gaan coderen.

Epic Titel: {titel}
Beschrijving: {body}

Antwoord UITSLUITEND met geldig JSON:
{{"needs_research": true, "research_question": "Specifieke wetenschappelijke & wiskundige onderzoeksvraag"}}
of
{{"needs_research": false, "research_question": ""}}
"""
        try:
            t_raw, t_model = vraag_ai_met_failover(triage_prompt, voorkeur_shufflen=True)
            t_raw = re.sub(r"^```json\s*|\s*```$", "", t_raw, flags=re.MULTILINE).strip()
            triage = json.loads(t_raw, strict=False)
            if triage.get("needs_research") and triage.get("research_question"):
                r_titel = f"[RESEARCH] Wetenschappelijke grondslag voor Epic #{epic_num}: {titel.replace('[EPIC]', '').strip()}"
                r_body = (
                    f"### 🔄 Bidirectioneel R&D-Verzoek vanuit Epic #{epic_num}\n"
                    f"*Aangevraagd door Chief Architect (`{t_model}`).*\n\n"
                    f"#### Onderzoeksvraag\n{triage['research_question']}\n\n"
                    f"#### Oorspronkelijke Epic Context\n{body}\n\n"
                    f"<!-- ORIGIN_EPIC:{epic_num} -->"
                )
                subprocess.run(["gh", "issue", "create", "--title", r_titel, "--body", r_body], check=True)
                subprocess.run([
                    "gh", "issue", "comment", epic_num, "--body",
                    f"### 🔬 Escalatie naar R&D-afdeling\n"
                    f"Dit Epic vereist eerst wetenschappelijke en wiskundige modellering. Er is automatisch een onderzoeksopdracht aangemaakt (`{r_titel}`). "
                    f"Zodra het R&D-dossier klaar is, wordt dit Epic automatisch hervat met de bewezen formules."
                ])
                print(f"SUCCESS: Epic #{epic_num} doorgestuurd naar R&D voor wetenschappelijke onderbouwing.")
                return
        except Exception as e:
            print(f"[Triage Waarschuwing] Direct door naar splitsing: {e}")

    os.makedirs("specs", exist_ok=True)

    # 2. Check of dit specifieke Epic al openstaande deeltaken heeft
    bestaande_check = subprocess.run(
        ["gh", "issue", "list", "--state", "open", "--search", f"[Epic #{epic_num} - Deeltaak", "--json", "number,title,body"],
        capture_output=True, text=True
    )
    bestaande_sub_issues = json.loads(bestaande_check.stdout) if bestaande_check.returncode == 0 and bestaande_check.stdout.strip() else []

    # Filter het epic zelf eruit — de GitHub search API matcht soms het epic
    # vanwege fuzzy matching op de titel. Alleen issues die écht met de
    # deeltaak-prefix beginnen zijn sub-issues.
    bestaande_sub_issues = [
        s for s in bestaande_sub_issues
        if str(s.get("number")) != str(epic_num)
        and s.get("title", "").startswith(f"[Epic #{epic_num} - Deeltaak")
    ]
    
    if bestaande_sub_issues:
        print(f"Bestaande {len(bestaande_sub_issues)} sub-issues gevonden voor Epic #{epic_num}, bevries nu hun specs...")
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

    # 3. Splits het Epic op in nieuwe parallelle deeltaken + bevroren specificaties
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
        f"### 🏗️ ASC-Core Hoofd-Architect: Epic opgesplitst in {len(aangemaakte_issues)} parallelle deeltaken\n\n"
        f"Alle specificaties zijn bevroren in `specs/` en de **20-Parallelle Matrix Fabriek** is gestart:\n\n"
        + "\n".join(aangemaakte_issues)
    )
    subprocess.run(["gh", "issue", "comment", epic_num, "--body", overzicht])
    print(f"SUCCESS: {len(aangemaakte_issues)} sub-issues & specs aangemaakt voor Epic #{epic_num}.")

if __name__ == "__main__":
    main()
