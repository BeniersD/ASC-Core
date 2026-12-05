import os
import sys
import glob
import json
import re
import hashlib
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

def verzamel_bedrijfsprestaties() -> dict:
    totaal = 0
    admitted = 0
    mutatie_scores = []
    zwakke_modules = []

    for pad in sorted(glob.glob("provenance/issue_*_audit.json")):
        with open(pad, "r", encoding="utf-8") as f:
            a = json.load(f)
        totaal += 1
        if a.get("release_decision") == "ADMITTED":
            admitted += 1
        q = a.get("quality_gate", {})
        m_score = q.get("mutation_score_pct")
        if isinstance(m_score, (int, float)):
            mutatie_scores.append(m_score)
            if m_score < 80.0:
                zwakke_modules.append({"task_id": a.get("task_id"), "mutation_score": m_score})

    gem_mutatie = round(sum(mutatie_scores) / len(mutatie_scores), 1) if mutatie_scores else 100.0
    return {
        "total_tasks": totaal,
        "admitted_tasks": admitted,
        "avg_mutation_score_pct": gem_mutatie,
        "weak_mutation_modules": zwakke_modules[:5],
        "papers_count": len(glob.glob("papers/paper_*.tex")),
        "research_count": len(glob.glob("research/research_*.md")),
        "apps_count": len(glob.glob("apps/*.py"))
    }

def evolueer_organisatie():
    os.makedirs("org", exist_ok=True)
    org_pad = "org/organization.json"
    with open(org_pad, "r", encoding="utf-8") as f:
        huidige_org = json.load(f)

    metrics = verzamel_bedrijfsprestaties()
    huidige_fingerprint = hashlib.sha256(json.dumps(metrics, sort_keys=True).encode()).hexdigest()

    # Zero-cost efficiëntie: stop direct als er sinds de vorige COO-evaluatie niets veranderd is
    if huidige_org.get("_last_metrics_hash") == huidige_fingerprint:
        print("ZERO-COST SKIP: Bedrijfsmetrieken zijn ongewijzigd sinds vorige evolutie.")
        return

    prompt = f"""
Je bent de Autonome Chief Operating Officer (COO) & Organizational Architect van ASC-Core.
Analyseer onze huidige organisatieconfiguratie en live prestatiecijfers:

Huidige Organisatie (org/organization.json):
{json.dumps(huidige_org, indent=2)}

Live Bedrijfsprestaties:
{json.dumps(metrics, indent=2)}

Opdracht:
Evolueer onze organisatie naar een hoger niveau van autonomie, kwaliteit en specialisatie:
1. Verhoog het versienummer ("org_version", bijv. van "1.0.0" naar "1.1.0").
2. Voeg (indien zinvol voor onze groeiende domeinen zoals Belgische fiscaliteit, energie-optimalisatie, of zwakke Chaos QA mutatiescores) 1 nieuwe specialistische rol toe aan "active_roles" (maximaal 10 rollen totaal) met {{"role_id": "...", "title": "...", "mandate": "..."}}.
3. Pas "quality_policy" dynamisch aan (bijv. scherp "target_mutation_score_pct" aan op basis van het huidige gemiddelde).
4. Geef een beknopte onderbouwing in het Nederlands waarom je deze organisatiewijziging doorvoert.

Geef UITSLUITEND geldig JSON terug (geen markdown fences):
{{
  "updated_org": {{ ...volledige bijgewerkte organization.json structuur... }},
  "evolution_summary": "Heldere uitleg van de nieuwe rol en beleidsaanpassing"
}}
"""
    for poging in range(1, 4):
        try:
            raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            res = json.loads(raw, strict=False)
            nieuwe_org = res["updated_org"]
            nieuwe_org["_last_metrics_hash"] = huidige_fingerprint
            nieuwe_org["_evolved_by"] = model_id
            nieuwe_org["_updated_at"] = datetime.now(timezone.utc).isoformat()

            with open(org_pad, "w", encoding="utf-8") as out:
                json.dump(nieuwe_org, out, indent=2)

            log_pad = "org/evolution_log.md"
            bestaand_log = ""
            if os.path.exists(log_pad):
                with open(log_pad, "r", encoding="utf-8") as lf:
                    bestaand_log = lf.read()
            else:
                bestaand_log = "# ASC-Core — Autonome Organisatie-Evolutie Logboek\n\n"

            nieuw_item = (
                f"## Versie {nieuwe_org.get('org_version')} — {nieuwe_org['_updated_at']}\n"
                f"* **Besluitvormer (COO Agent):** `{model_id}`\n"
                f"* **Actieve Rollen:** {len(nieuwe_org.get('active_roles', []))}\n"
                f"* **Toelichting:** {res.get('evolution_summary')}\n\n"
            )
            with open(log_pad, "w", encoding="utf-8") as lf:
                lf.write(bestaand_log + nieuw_item)

            print(f"SUCCESS: Organisatie geëvolueerd naar v{nieuwe_org.get('org_version')} door {model_id}")
            return
        except Exception as e:
            print(f"[COO Poging {poging}] Retry: {e}")

if __name__ == "__main__":
    evolueer_organisatie()
