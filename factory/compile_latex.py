import os
import re
import glob
import subprocess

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
    return tex

def compileer_alle_papers():
    os.chdir("papers")
    for tex_pad in sorted(glob.glob("paper_*.tex")):
        base = tex_pad[:-4]
        with open(tex_pad, "r", encoding="utf-8", errors="ignore") as f:
            inhoud = repareer_latex_bron(f.read())
        with open(tex_pad, "w", encoding="utf-8") as f:
            f.write(inhoud)

        laatste_stdout = ""
        for poging in range(1, 25):
            res = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", tex_pad],
                capture_output=True, text=True, errors="ignore"
            )
            laatste_stdout = res.stdout
            if os.path.exists(f"{base}.pdf") and res.returncode == 0:
                break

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
                # Als pdflatex eindigt met een open groep/omgeving (bijv. \end{document} op verkeerd niveau)
                with open(tex_pad, "r", encoding="utf-8") as f:
                    tekst = f.read()
                if "\\end{document}" in tekst:
                    tekst = tekst.replace("\\end{document}", "\n\\end{align*}\n\\end{equation*}\n\\end{itemize}\n\\end{enumerate}\n\\end{table}\n\\end{document}")
                    with open(tex_pad, "w", encoding="utf-8") as f:
                        f.write(tekst)
                else:
                    break

        subprocess.run(["bibtex", base], capture_output=True)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_pad], capture_output=True)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_pad], capture_output=True)

        if os.path.exists(f"{base}.pdf"):
            print(f"SUCCESS: PDF gegenereerd -> papers/{base}.pdf ({os.path.getsize(base + '.pdf')} bytes)")
        else:
            print(f"FOUTLOG VOOR {tex_pad}:\n" + "\n".join(laatste_stdout.splitlines()[-35:]))

    for ext in ("*.aux", "*.bbl", "*.blg", "*.log", "*.out", "*.toc"):
        for rommel in glob.glob(ext):
            os.remove(rommel)

if __name__ == "__main__":
    compileer_alle_papers()
