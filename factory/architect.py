import os
import glob
import json
import re
from groq import Groq
from google import genai

def haal_bestaande_modules_op() -> str:
    overzicht = []
    for pad in sorted(glob.glob("specs/*.json")):
        with open(pad, "r", encoding="utf-8") as f:
            s = json.load(f)
        tid = s.get("task_id")
        if os.path.exists(f"src/{tid}.py"):
            overzicht.append(f"- from src.{tid} import {s.get('function_name')}  # {s.get('goal')}")
    return "\n".join(overzicht) if overzicht else "Nog geen bestaande modules."

def vraag_ai_spec(issue_nummer: str, titel: str, beschrijving: str) -> dict:
    bestaande = haal_bestaande_modules_op()
    prompt = f"""
Je bent de METIS Specification Architect (Stage 1).
Vertaal de gebruikerswens naar een strikte JSON-specificatie voor een Python-module.

Bestaande geverifieerde modules in dit bedrijf (mogen geïmporteerd en hergebruikt worden!):
{bestaande}

Nieuw Issue #{issue_nummer}: {titel}
Details: {beschrijving}

Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg) met exact deze structuur:
{{
  "task_id": "issue_{issue_nummer}",
  "version": "1.0",
  "function_name": "korte_snake_case_functienaam",
  "goal": "heldere beschrijving van wat de functie doet inclusief type-hints",
  "constraints": [
    "eis 1",
    "eis 2"
  ],
  "verification_assertions": [
    "assert functie_naam(input1) == verwacht1",
    "assert functie_naam(input2) == verwacht2"
  ]
}}
Zorg dat 'verification_assertions' 3 tot 5 concrete Python assert-regels bevatten die de functie exact aanroepen met 'function_name'.
"""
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
                temperature=0.1
            )
            raw = resp.choices[0].message.content.strip()
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            return json.loads(raw)
        except Exception as e:
            print(f"Groq architect melding: {e} -> Schakel over naar Gemini...")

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

    raise RuntimeError("Geen werkende AI-sleutel voor Architect.")

def main():
    issue_num = os.environ.get("ISSUE_NUMBER", "0")
    titel = os.environ.get("ISSUE_TITLE", "")
    body = os.environ.get("ISSUE_BODY", "")

    spec = vraag_ai_spec(issue_num, titel, body)
    os.makedirs("specs", exist_ok=True)
    pad = f"specs/issue_{issue_num}.json"
    with open(pad, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2)
    print(f"SUCCESS: Specificatie bevroren op {pad}")

if __name__ == "__main__":
    main()
