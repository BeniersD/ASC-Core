import os
import sys
import json
import re
import hashlib
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from ai_router import vraag_ai_met_failover

def schoon_latex_op(tekst: str) -> str:
    tekst = tekst.strip()
    tekst = re.sub(r"^```(?:latex|tex)?\s*|\s*```$", "", tekst, flags=re.MULTILINE).strip()
    return tekst

def genereer_paper_architectuur(issue_num: str, titel: str, beschrijving: str):
    """Stap 1: Principal Investigator ontwerpt de 10-delige postdoc-structuur + BibTeX."""
    prompt = f"""
You are a Tenured Professor and Principal Investigator leading a postdoc research group at ASC-Core.
Design an academic paper outline (target length: ~40 pages when compiled in LaTeX, IEEE/Springer journal standard) for:

Title: {titel}
Research Scope: {beschrijving}

Return ONLY valid JSON (no markdown fences, keep strings concise so the JSON never truncates) with:
1. "paper_title": Formal academic title
2. "abstract": Rigorous 200-word academic abstract in clean LaTeX
3. "keywords": Comma-separated academic keywords
4. "bibtex": A clean BibTeX string with 10 foundational academic references (@article, @inproceedings) and citation keys (e.g., Smith2023, VREG2024). Escape newlines as \\n.
5. "sections": An array of 10 deep academic sections:
   - Section 1: Introduction & Motivation
   - Section 2: Related Work & State-of-the-Art Survey
   - Section 3: Mathematical Preliminaries & System Model
   - Section 4: Formal Optimization & Control Formulation
   - Section 5: Theoretical Guarantees, Theorems & Proofs
   - Section 6: Algorithmic Design & Big-O Complexity Analysis
   - Section 7: Stochastic & Adversarial Robustness Analysis
   - Section 8: Experimental Setup & Benchmark Scenarios
   - Section 9: Empirical Results, Sensitivity & Ablation Study
   - Section 10: Discussion, Limitations & Future Research Directions
   Each item in "sections" must have: {{"index": 1, "title": "...", "objectives": "Key theorems, equations, and subsections to write"}}.
"""
    plan = None
    model_id = "AI-PI"
    for poging in range(1, 4):
        try:
            raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
            raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
            plan = json.loads(raw, strict=False)
            if isinstance(plan, dict) and "sections" in plan:
                break
        except Exception as e:
            print(f"[PI Poging {poging}] JSON parse retry: {e}")
            plan = None

    if not plan:
        raise RuntimeError("Kon geen geldig paper-plan genereren na 3 pogingen.")

    plan["_pi_model"] = model_id
    os.makedirs(f"papers/work_{issue_num}", exist_ok=True)
    with open(f"papers/work_{issue_num}/plan.json", "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
    with open(f"papers/work_{issue_num}/references.bib", "w", encoding="utf-8") as f:
        f.write(plan.get("bibtex", "") + "\n")
    print(f"SUCCESS: Postdoc paper outline (10 hoofdstukken) ontworpen door {model_id}")

def schrijf_sectie(issue_num: str, sec_index: int):
    """Stap 2: Een gespecialiseerde Postdoc-onderzoeker schrijft één diepgaand hoofdstuk (~1200-1800 woorden in LaTeX)."""
    with open(f"papers/work_{issue_num}/plan.json", "r", encoding="utf-8") as f:
        plan = json.load(f)

    sectie = next((s for s in plan["sections"] if int(s["index"]) == sec_index), None)
    if not sectie:
        print(f"Sectie {sec_index} niet gevonden.")
        return

    bib_inhoud = ""
    bib_pad = f"papers/work_{issue_num}/references.bib"
    if os.path.exists(bib_pad):
        with open(bib_pad, "r", encoding="utf-8") as bf:
            bib_inhoud = bf.read()

    prompt = f"""
You are a Postdoctoral Researcher writing Section {sec_index} of a flagship 40-page peer-reviewed academic paper in LaTeX.

Paper Title: {plan['paper_title']}
Section {sec_index}: {sectie['title']}
Section Objectives: {sectie['objectives']}

Available BibTeX keys to cite using \\cite{{key}}:
{bib_inhoud[:3500]}

STRICT ACADEMIC & LATEX REQUIREMENTS:
1. Write at an exhaustive, rigorous postdoctoral level (aim for 1,200 to 1,800 words of dense academic prose, equations, and analysis so the full 10-section manuscript reaches ~40 pages).
2. Start directly with `\\section{{{sectie['title']}}}` and organize into multiple `\\subsection{{...}}` and `\\subsubsection{{...}}` blocks.
3. Include formal mathematical definitions (`\\begin{{definition}}`), theorems (`\\begin{{theorem}}`), lemmas (`\\begin{{lemma}}`), and step-by-step proofs (`\\begin{{proof}}`), multi-line derivations (`\\begin{{align}}`), and structured `booktabs` tables (`\\toprule`, `\\midrule`, `\\bottomrule`).
4. Do NOT include `\\documentclass`, `\\begin{{document}}`, or `\\end{{document}}` (only the section body).
5. Escape special LaTeX characters properly (`\\%`, `\\&`, `\\#`, `\\$`) and ensure all math environments (`$...$`, `\\[...\\]`, `\\begin{{align}}`) are strictly balanced so `pdflatex` compiles cleanly without errors.

Output ONLY valid LaTeX code for this section.
"""
    raw, model_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
    latex_sec = schoon_latex_op(raw)

    sec_pad = f"papers/work_{issue_num}/sec_{sec_index:02d}.tex"
    with open(sec_pad, "w", encoding="utf-8") as f:
        f.write(f"% Author Model: {model_id}\n{latex_sec}\n")
    print(f"SUCCESS: Sectie {sec_index} geschreven door {model_id} ({len(latex_sec)} tekens)")

def assembleer_manuscript(issue_num: str):
    """Stap 3: Voegt alle 10 hoofdstukken samen tot één meester-LaTeX manuscript."""
    with open(f"papers/work_{issue_num}/plan.json", "r", encoding="utf-8") as f:
        plan = json.load(f)

    secties_tex = []
    for idx in range(1, 11):
        sec_pad = f"papers/work_{issue_num}/sec_{idx:02d}.tex"
        if os.path.exists(sec_pad):
            with open(sec_pad, "r", encoding="utf-8") as sf:
                secties_tex.append(sf.read())

    titel = plan.get("paper_title", f"ASC-Core Research Monograph #{issue_num}")
    abstract = schoon_latex_op(plan.get("abstract", ""))
    keywords = plan.get("keywords", "Autonomous Systems, Optimization, Formal Verification")

    master_tex = f"""\\documentclass[11pt,a4paper]{{article}}
\\usepackage[utf8]{{inputenc}}
\\usepackage[T1]{{fontenc}}
\\usepackage{{amsmath,amssymb,amsthm,amsfonts}}
\\usepackage{{booktabs,array,longtable}}
\\usepackage{{geometry}}
\\usepackage{{hyperref}}
\\usepackage{{microtype}}
\\geometry{{margin=2.5cm}}

\\newtheorem{{theorem}}{{Theorem}}[section]
\\newtheorem{{lemma}}[theorem]{{Lemma}}
\\newtheorem{{proposition}}[theorem]{{Proposition}}
\\newtheorem{{corollary}}[theorem]{{Corollary}}
\\theoremstyle{{definition}}
\\newtheorem{{definition}}{{Definition}}[section]
\\newtheorem{{remark}}{{Remark}}[section]

\\title{{\\textbf{{{titel}}}}}
\\author{{ASC-Core Autonomous Postdoctoral Research Division\\\\\\small\\texttt{{https://github.com}}}}
\\date{{\\today}}

\\begin{{document}}
\\maketitle

\\begin{{abstract}}
{abstract}
\\end{{abstract}}

\\noindent\\textbf{{Keywords:}} {keywords}

\\tableofcontents
\\newpage

{chr(10).join(secties_tex)}

\\newpage
\\bibliographystyle{{plain}}
\\bibliography{{references}}

\\end{{document}}
"""
    os.makedirs("papers", exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "_", titel.lower()).strip("_")
    korte_slug = "_".join(slug.split("_")[:6])
    master_pad = f"papers/paper_{issue_num}_{korte_slug}.tex" if korte_slug else f"papers/paper_{issue_num}.tex"
    with open(master_pad, "w", encoding="utf-8") as f:
        f.write(master_tex)

    # Kopieer references.bib naast master_pad voor pdflatex/bibtex
    bib_src = f"papers/work_{issue_num}/references.bib"
    if os.path.exists(bib_src):
        with open(bib_src, "r", encoding="utf-8") as bf:
            with open("papers/references.bib", "w", encoding="utf-8") as bo:
                bo.write(bf.read())

    print(f"SUCCESS: Volledig LaTeX manuscript opgeslagen op {master_pad}")

if __name__ == "__main__":
    modus = sys.argv[1]
    issue_nr = sys.argv[2]
    if modus == "plan":
        genereer_paper_architectuur(issue_nr, os.environ.get("ISSUE_TITLE", ""), os.environ.get("ISSUE_BODY", ""))
    elif modus == "section":
        schrijf_sectie(issue_nr, int(sys.argv[3]))
    elif modus == "assemble":
        assembleer_manuscript(issue_nr)
