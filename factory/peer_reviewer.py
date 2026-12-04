import os
import sys
import json
import re
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

def voer_peer_review_uit(issue_num: str):
    """3 onafhankelijke AI-Referees beoordelen het samengevoegde 40-pagina LaTeX-manuscript en genereren een Rebuttal & Errata Appendix."""
    tex_pad = f"papers/paper_{issue_num}.tex"
    if not os.path.exists(tex_pad):
        print(f"Geen manuscript gevonden op {tex_pad}")
        return

    with open(tex_pad, "r", encoding="utf-8") as f:
        manuscript = f.read()

    # Neem de structuur, abstract, stellingen en sectie-openingen als review-context
    excerpt = manuscript[:18000]
    reviews = []

    for referee_nr in range(1, 4):
        prompt = f"""
You are Anonymous Peer Reviewer #{referee_nr} for a top-tier IEEE/ACM/Springer academic journal.
Critically evaluate this postdoctoral LaTeX manuscript excerpt for mathematical rigor, theorem consistency, notation clarity, and algorithmic complexity claims:

{excerpt}

Provide a sharp, constructive peer review (200-300 words) listing:
1. Major Strengths
2. Technical & Mathematical Critique (e.g., edge cases, notation alignment across sections, proof assumptions)
3. Recommendation (Accept with Minor Revisions / Major Revisions)
"""
        try:
            review_tekst, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
            reviews.append({"referee": referee_nr, "model": model_id, "comments": review_tekst.strip()})
            print(f"[Peer Review] Referee #{referee_nr} ({model_id}) heeft beoordeling afgerond.")
        except Exception as e:
            print(f"[Peer Review Waarschuwing] Referee #{referee_nr} overgeslagen: {e}")

    if not reviews:
        return

    # Genereer een officiële LaTeX Appendix: Peer Review & Author Rebuttal / Formal Errata
    rebuttal_prompt = f"""
You are the Principal Investigator of ASC-Core responding to 3 anonymous journal referees.
Based on their critiques below, write a formal LaTeX Appendix section (`\\appendix\\section{{Independent Peer Review, Formal Errata, and Author Rebuttal}}`) that:
1. Summarizes the 3 referee evaluations in a clean `booktabs` summary table.
2. Provides rigorous mathematical clarifications, boundary-condition refinements, and formal errata addressing every critique raised.
3. Outputs ONLY valid LaTeX code (no markdown fences, no \\documentclass).

Referee Reports:
{json.dumps(reviews, indent=2)}
"""
    rebuttal_tex, pi_model = vraag_ai_met_failover(rebuttal_prompt, voorkeur_shufflen=True)
    rebuttal_tex = re.sub(r"^```(?:latex|tex)?\s*|\s*```$", "", rebuttal_tex, flags=re.MULTILINE).strip()

    # Voeg de Peer Review Appendix in vlak vóór \bibliographystyle{plain}
    if "\\bibliographystyle{plain}" in manuscript:
        manuscript = manuscript.replace(
            "\\bibliographystyle{plain}",
            f"\n% --- Adversarial Peer Review & Rebuttal ({pi_model}) ---\n{rebuttal_tex}\n\n\\bibliographystyle{{plain}}"
        )
        with open(tex_pad, "w", encoding="utf-8") as f:
            f.write(manuscript)

    with open(f"papers/paper_{issue_num}_reviews.json", "w", encoding="utf-8") as rf:
        json.dump({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "issue_number": issue_num,
            "referees": reviews,
            "rebuttal_author": pi_model
        }, rf, indent=2)

    print(f"SUCCESS: Peer Review Appendix toegevoegd aan {tex_pad}")

if __name__ == "__main__":
    voer_peer_review_uit(sys.argv[1])
