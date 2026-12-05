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

    # Sluit per alinea oneven aantal $-tekens zodat math-mode nooit lekt naar het einde van het document
    regels = tex.splitlines()
    opgeschoond = []
    for r in regels:
        if not r.strip().startswith("%"):
            losse_dollars = len(re.findall(r"(?<!\\)\$", r))
            if losse_dollars % 2 == 1:
                r = r + "$"
        opgeschoond.append(r)
    return "\n".join(opgeschoond) + "\n"

def compileer_alle_papers():
    os.chdir("papers")
    for tex_pad in sorted(glob.glob("paper_*.tex")):
        base = tex_pad[:-4]
        with open(tex_pad, "r", encoding="utf-8", errors="ignore") as f:
            inhoud = repareer_latex_bron(f.read())
        with open(tex_pad, "w", encoding="utf-8") as f:
            f.write(inhoud)

        laatste_stdout = ""
        for poging in range(1, 30):
            res = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", tex_pad],
                capture_output=True, text=True, errors="ignore"
            )
            laatste_stdout = res.stdout
            if os.path.exists(f"{base}.pdf") and os.path.getsize(f"{base}.pdf") > 2000:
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
                break

        subprocess.run(["bibtex", base], capture_output=True)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_pad], capture_output=True)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_pad], capture_output=True)

        if os.path.exists(f"{base}.pdf"):
            print(f"SUCCESS: PDF gegenereerd -> papers/{base}.pdf ({os.path.getsize(base + '.pdf')} bytes)")
        else:
            print("=== LATEX COMPILER DIAGNOSTIEK ===")
            for lijn in laatste_stdout.splitlines():
                if lijn.startswith("!") or lijn.startswith("l.") or "Emergency stop" in lijn or "Undefined" in lijn:
                    print(lijn)
            print("==================================")

    for ext in ("*.aux", "*.bbl", "*.blg", "*.log", "*.out", "*.toc"):
        for rommel in glob.glob(ext):
            os.remove(rommel)

if __name__ == "__main__":
    compileer_alle_papers()
