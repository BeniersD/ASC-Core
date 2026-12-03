import os
import sys
import json
import re
import subprocess
from groq import Groq
from google import genai
import anthropic

sys.path.insert(0, os.path.dirname(__file__))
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
    claude_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if claude_key:
        try:
            client = anthropic.Anthropic(api_key=claude_key)
            resp = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=4096,
                temperature=0.2,
                messages=[{"role": "user", "content": prompt}]
            )
            raw = resp.content[0].text.strip()
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            return json.loads(raw)
        except Exception as e:
            print(f"Claude Epic Splitter overgeslagen: {e}")

    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            client = Groq(api_key=groq_key)
            modellen = [
                m.id for m in client.models.list().data
                if "whisper" not in m.id and "guard" not in m.id and "tts" not in m.id
            ]
            gekozen = next((m for m in modellen if "70b" in m or "qwen" in m or "llama" in m), modellen[0])
            resp = client.chat.completions.create(
                model=gekozen,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2
            )
            raw = resp.choices[0].message.content.strip()
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            return json.loads(raw)
        except Exception as e:
            print(f"Groq Epic Splitter overgeslagen: {e}")

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if gemini_key:
        client = genai.Client(api_key=gemini_key)
        resp = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        raw = resp.text.strip()
        raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
        return json.loads(raw)

    raise RuntimeError("Geen AI-sleutel beschikbaar voor Hoofd-Architect.")

def main():
    epic_num = os.environ.get("ISSUE_NUMBER", "0")
    titel = os.environ.get("ISSUE_TITLE", "")
    body = os.environ.get("ISSUE_BODY", "")

    os.makedirs("specs", exist_ok=True)

    # Kijk eerst of er al losse openstaande sub-issues voor deze Epic bestaan!
    bestaande_check = subprocess.run(
        ["gh", "issue", "list", "--state", "open", "--search", f"[Epic #{epic_num} - Deeltaak", "--json", "number,title,body"],
        capture_output=True, text=True
    )
    bestaande_sub_issues = json.loads(bestaande_check.stdout) if bestaande_check.returncode == 0 and bestaande_check.stdout.strip() else []

    aangemaakte_issues = []

    if bestaande_sub_issues:
        print(f"Bestaande {len(bestaande_sub_issues)} sub-issues gevonden voor Epic #{epic_num}, bevries nu hun specs...")
        for sub in bestaande_sub_issues:
            sub_num = str(sub["number"])
            spec_pad = f"specs/issue_{sub_num}.json"
            if not os.path.exists(spec_pad):
                spec = vraag_ai_spec(sub_num, sub["title"], sub["body"])
                with open(spec_pad, "w", encoding="utf-8") as f:
                    json.dump(spec, f, indent=2)
                print(f"Spec opgeslagen: {spec_pad}")
        return

    # Geen bestaande sub-issues? Splits de Epic dan op en maak ze aan:
    taken = splits_epic_in_taken(titel, body)[:20]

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
