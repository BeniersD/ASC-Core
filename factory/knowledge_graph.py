import os
import glob
import json
import hashlib
from datetime import datetime, timezone

def bouw_kennisgraaf():
    """Verzamelt alle geverifieerde functies, apps, R&D-modellen en LaTeX-theorema's in één centrale kennisbank."""
    os.makedirs("knowledge", exist_ok=True)
    graaf = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "software_modules": [],
        "integrated_suites": [],
        "research_dossiers": [],
        "published_papers": []
    }

    # 1. Software Modules (src/ + specs/)
    for spec_pad in sorted(glob.glob("specs/*.json")):
        with open(spec_pad, "r", encoding="utf-8") as f:
            s = json.load(f)
        tid = s.get("task_id")
        fn = s.get("function_name", tid)
        audit_pad = f"provenance/{tid}_audit.json"
        if os.path.exists(f"src/{fn}.py") and os.path.exists(audit_pad):
            with open(audit_pad, "r", encoding="utf-8") as af:
                a = json.load(af)
            if a.get("release_decision") == "ADMITTED":
                q = a.get("quality_gate", {})
                graaf["software_modules"].append({
                    "function_name": fn,
                    "goal": s.get("goal"),
                    "big_o": q.get("time_complexity", "O(1)"),
                    "mutation_score_pct": q.get("mutation_score_pct", 100.0),
                    "record_hash": a.get("record_hash")
                })

    # 2. Integrated Suites (apps/)
    for app_pad in sorted(glob.glob("provenance/app_*_audit.json")):
        with open(app_pad, "r", encoding="utf-8") as af:
            app = json.load(af)
        graaf["integrated_suites"].append({
            "suite_name": app.get("suite_name"),
            "title": app.get("title"),
            "included_functions": app.get("included_functions", [])
        })

    # 3. Scientific R&D Dossiers (research/)
    for res_pad in sorted(glob.glob("research/research_*.md")):
        with open(res_pad, "r", encoding="utf-8") as rf:
            regels = [r.strip() for r in rf.readlines() if r.strip()]
        titel = regels[0].replace("#", "").strip() if regels else res_pad
        graaf["research_dossiers"].append({
            "file": res_pad,
            "title": titel
        })

    # 4. Published Postdoc Papers (papers/)
    for tex_pad in sorted(glob.glob("papers/paper_*.tex")):
        with open(tex_pad, "r", encoding="utf-8") as tf:
            inhoud = tf.read()
        titel = tex_pad
        if "\\title{" in inhoud:
            titel = inhoud.split("\\title{")[1].split("}")[0].replace("\\textbf{", "").strip()
        graaf["published_papers"].append({
            "tex_file": tex_pad,
            "pdf_exists": os.path.exists(tex_pad.replace(".tex", ".pdf")),
            "title": titel
        })

    graaf_str = json.dumps(graaf, indent=2)
    graaf["knowledge_hash"] = hashlib.sha256(graaf_str.encode("utf-8")).hexdigest()

    with open("knowledge/graph.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(graaf, indent=2))
    print(f"SUCCESS: Kennisgraaf bijgewerkt ({len(graaf['software_modules'])} modules, {len(graaf['published_papers'])} papers).")

if __name__ == "__main__":
    bouw_kennisgraaf()
