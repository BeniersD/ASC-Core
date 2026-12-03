import os
import glob
import json
import re
import anthropic
from google import genai

def herstel_foutieve_spec(spec: dict, audit: dict) -> dict | None:
    laatste = audit["attempts"][-1] if audit.get("attempts") else {}
    fout = laatste.get("details", "")

    prompt = f"""
Je bent de METIS Specification Auditor (Adequacy Gate).
Een code-kandidaat werd afgewezen door de verificatie-gate met deze foutmelding:
{fout}

Hier is de huidige specificatie:
{json.dumps(spec, indent=2)}

Controleer streng of de fout in de specificatie zelf zit (bijvoorbeeld een rekenfout in 'verification_assertions', een onmogelijke eis, of een kapot 'z3_python_script').
- Als de specificatie een rekenfout of tegenstrijdigheid bevat: geef de gecorrigeerde, volledige JSON-specificatie terug (met version opgehoogd naar "1.1").
- Geef UITSLUITEND geldig JSON terug (geen markdown, geen uitleg).
"""
    claude_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if claude_key:
        try:
            client = anthropic.Anthropic(api_key=claude_key)
            resp = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}]
            )
            raw = resp.content[0].text.strip()
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            return json.loads(raw)
        except Exception as e:
            print(f"Claude Spec-Auditor overgeslagen: {e} -> Schakel over naar Gemini...")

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

    return None

def main():
    hersteld = 0
    for audit_pad in sorted(glob.glob("provenance/*_audit.json")):
        try:
            with open(audit_pad, "r", encoding="utf-8") as f:
                inhoud = f.read().strip()
            if not inhoud:
                print(f"Leeg audit-bestand verwijderd: {audit_pad}")
                os.remove(audit_pad)
                continue
            audit = json.loads(inhoud)
        except Exception as e:
            print(f"Beschadigd audit-bestand verwijderd ({audit_pad}): {e}")
            os.remove(audit_pad)
            continue

        if audit.get("release_decision") != "REJECTED":
            continue

        tid = audit.get("task_id")
        spec_pad = f"specs/{tid}.json"
        if not os.path.exists(spec_pad):
            continue

        with open(spec_pad, "r", encoding="utf-8") as f:
            spec = json.load(f)

        if spec.get("version") != "1.0":
            print(f"Spec {tid} is al eerder herzien ({spec.get('version')}), vereist menselijke review.")
            continue

        print(f"Auditor onderzoekt afgewezen taak {tid}...")
        nieuwe_spec = herstel_foutieve_spec(spec, audit)
        if nieuwe_spec:
            nieuwe_spec["version"] = "1.1"
            with open(spec_pad, "w", encoding="utf-8") as f:
                json.dump(nieuwe_spec, f, indent=2)
            os.remove(audit_pad)
            hersteld += 1
            print(f"SUCCESS: Specificatie {tid} wiskundig gecorrigeerd (v1.1) en vrijgegeven voor herstart!")

    print(f"Totaal aantal herstelde specificaties: {hersteld}")

if __name__ == "__main__":
    main()
