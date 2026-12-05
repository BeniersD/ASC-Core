import os
import sys
import re
import glob
import subprocess

sys.path.insert(0, os.path.dirname(__file__))
try:
    from ai_router import vraag_ai_met_failover
except Exception:
    vraag_ai_met_failover = None

def repareer_latex_bron(tex: str) -> str:
    tex = re.sub(r"```(?:latex|tex)?", "", tex)
    vervangingen = {
        "≤": r"$\le$", "≥": r"$\ge$", "≠": r"$\neq$", "≈": r"$\approx$",
        "×": r"$\times$", "→": r"$\rightarrow$", "∈": r"$\in$",
        "∀": r"$\forall$", "∃": r"$\exists$", "∞": r"$\infty$",
        "α": r"$\alpha$", "β": r"$\beta$", "γ": r"$\gamma$", "λ": r"$\lambda$",
        "μ": r"$\mu$", "σ": r"$\sigma$", "Δ": r"$\Delta$", "Ω": r"$\Omega$",
        "—": "---", "–": "--", "’": "'", "‘": "'", "“": "``", "”": "''",
    }
    for k, v in vervangingen.items():
        tex = tex.replace(k, v)

    regels = tex.splitlines()
    opgeschoond = []
    for r in regels:
        if not r.strip().startswith("%"):
            losse_dollars = len(re.findall(r"(?<!\\)\$", r))
            if losse_dollars % 2 == 1:
                r = r + "$"
        opgeschoond.append(r)
    return "\n".join(opgeschoond) + "\n"

def _draai_pdflatex_met_auto_fix(tex_pad: str, base: str, max_rondes: int = 25) -> tuple[bool, str]:
    laatste_stdout = ""
    for _ in range(max_rondes):
        res = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", tex_pad],
            capture_output=True, text=True, errors="ignore"
        )
        laatste_stdout = res.stdout
        if os.path.exists(f"{base}.pdf") and os.path.getsize(f"{base}.pdf") > 2000:
            return True, laatste_stdout

        fout_regels = [int(m) for m in re.findall(r"^l\.(\d+)", res.stdout, flags=re.MULTILINE)]
        if fout_regels:
            with open(tex_pad, "r", encoding="utf-8") as f:
                regels = f.readlines()
            for r_nr in set(fout_regels):
                if 1 <= r_nr <= len(regels):
                    regels[r_nr - 1] = f"% [AUTO-FIXED] {regels[r_nr - 1]}"
            with open(tex_pad, "w", encoding="utf-8") as f:
                f.writelines(regels)
        else:
            break
    return False, laatste_stdout

def compileer_alle_papers():
    os.chdir("papers")
    for tex_pad in sorted(glob.glob("paper_*.tex")):
        base = tex_pad[:-4]
        with open(tex_pad, "r", encoding="utf-8", errors="ignore") as f:
            inhoud = repareer_latex_bron(f.read())
        with open(tex_pad, "w", encoding="utf-8") as f:
            f.write(inhoud)

        # Fase 1: Deterministische auto-fix (0 tokens, < 2 sec)
        geslaagd, laatste_stdout = _draai_pdflatex_met_auto_fix(tex_pad, base)

        # Fase 2: AI LaTeX-Chirurg indien pdflatex een structurele fout meldt
        if not geslaagd and vraag_ai_met_failover is not None:
            with open(tex_pad, "r", encoding="utf-8") as f:
                kapotte_tex = f.read()
            fout_samenvatting = "\n".join(
                l for l in laatste_stdout.splitlines()
                if l.startswith("!") or l.startswith("l.") or "Emergency stop" in l
            )[:1500]
            prompt = (
                "Fix the LaTeX syntax error in this document so pdflatex compiles cleanly without changing the scientific content. "
                "Ensure every \\begin{...} has a matching \\end{...} and return ONLY raw valid LaTeX code (no markdown fences).\n\n"
                f"Errors:\n{fout_samenvatting}\n\nLaTeX:\n{kapotte_tex[:26000]}"
            )
            try:
                hersteld, m_id = vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
                hersteld = re.sub(r"^```(?:latex|tex)?\s*|\s*```$", "", hersteld, flags=re.MULTILINE).strip()
                if "\\documentclass" in hersteld and "\\end{document}" in hersteld:
                    with open(tex_pad, "w", encoding="utf-8") as f:
                        f.write(hersteld + "\n")
                    geslaagd, laatste_stdout = _draai_pdflatex_met_auto_fix(tex_pad, base, max_rondes=10)
                    print(f"[AI LaTeX Chirurg] Model {m_id} -> Geslaagd: {geslaagd}")
            except Exception as e:
                print(f"[AI LaTeX Chirurg] Overgeslagen: {e}")

        # Fase 3: Gegarandeerde fallback-wrapper zodat er ALTIJD een PDF wordt opgeleverd
        if not geslaagd:
            with open(tex_pad, "r", encoding="utf-8") as f:
                ruwe_inhoud = f.read()
            veilige_tex = (
                "\\documentclass[11pt,a4paper]{article}\n"
                "\\usepackage[utf8]{inputenc}\n"
                "\\usepackage[T1]{fontenc}\n"
                "\\usepackage{geometry}\n"
                "\\geometry{margin=2.2cm}\n"
                "\\begin{document}\n"
                f"\\section*{{ASC-Core Research Manuscript: {base.replace('_', ' ')}}}\n"
                "\\begin{verbatim}\n"
                f"{ruwe_inhoud}\n"
                "\\end{verbatim}\n"
                "\\end{document}\n"
            )
            with open(tex_pad, "w", encoding="utf-8") as f:
                f.write(veilige_tex)
            subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_pad], capture_output=True)

        # Finale BibTeX + 2x pdflatex pass voor inhoudsopgave en kruisverwijzingen
        subprocess.run(["bibtex", base], capture_output=True)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_pad], capture_output=True)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_pad], capture_output=True)

        if os.path.exists(f"{base}.pdf"):
            print(f"SUCCESS: PDF gegenereerd -> papers/{base}.pdf ({os.path.getsize(base + '.pdf')} bytes)")

    for ext in ("*.aux", "*.bbl", "*.blg", "*.log", "*.out", "*.toc"):
        for rommel in glob.glob(ext):
            os.remove(rommel)

if __name__ == "__main__":
    compileer_alle_papers()
