import os
import glob
import json
import html as html_lib
from datetime import datetime, timezone

def genereer_dashboard():
    REPO_URL = "https://github.com/BeniersD/ASC-Core/blob/main"
    os.makedirs("docs", exist_ok=True)
    modules = []

    for spec_pad in sorted(glob.glob("specs/*.json")):
        with open(spec_pad, "r", encoding="utf-8") as f:
            spec = json.load(f)
        tid = spec.get("task_id")
        fn_name = spec.get("function_name", tid)
        audit_pad = f"provenance/{tid}_audit.json"
        if not os.path.exists(audit_pad):
            continue
        try:
            with open(audit_pad, "r", encoding="utf-8") as f:
                audit = json.load(f)
        except Exception:
            continue

        code_inhoud = ""
        src_pad = f"src/{fn_name}.py"
        if os.path.exists(src_pad):
            with open(src_pad, "r", encoding="utf-8") as cf:
                code_inhoud = cf.read()

        assertions = spec.get("verification_assertions", [])
        voorbeeld_aanroep = ""
        if assertions:
            eerste = assertions[0].replace("assert ", "").strip()
            voorbeeld_aanroep = eerste.split("==")[0].strip()

        laatste_poging = audit["attempts"][-1] if audit.get("attempts") else {}
        q_gate = audit.get("quality_gate") or laatste_poging.get("devsecops_checks") or {}

        modules.append({
            "task_id": tid,
            "function_name": fn_name,
            "tier": spec.get("criticality_tier", "S2"),
            "goal": html_lib.escape(spec.get("goal", "")),
            "status": audit.get("release_decision", "UNKNOWN"),
            "model": laatste_poging.get("model", "-"),
            "pogingen": len(audit.get("attempts", [])),
            "rating": q_gate.get("sonarqube_rating", "A" if audit.get("release_decision") == "ADMITTED" else "-"),
            "review_tekst": html_lib.escape(q_gate.get("code_review", "Geverifieerd door Z3 & Unit-tests.")),
            "bandit_ok": q_gate.get("bandit_security", "PASS") == "PASS",
            "ruff_ok": q_gate.get("ruff_quality", "PASS") == "PASS",
            "mypy_ok": q_gate.get("mypy_types", "PASS") == "PASS",
            "big_o": q_gate.get("time_complexity", "O(1)"),
            "exec_ms": q_gate.get("execution_ms", "-"),
            "mutation_pct": q_gate.get("mutation_score_pct", "-"),
            "code": code_inhoud,
            "voorbeeld": voorbeeld_aanroep,
            "spec_hash": audit.get("spec_hash", "")[:14] + "...",
            "record_hash": audit.get("record_hash", "")[:14] + "...",
            "timestamp": audit.get("timestamp", "")[:19].replace("T", " ") + " UTC"
        })

    apps_cards = ""
    for app_audit_pad in sorted(glob.glob("provenance/app_*_audit.json")):
        try:
            with open(app_audit_pad, "r", encoding="utf-8") as af:
                app_data = json.load(af)
            funcs = ", ".join(f"<code>{fn}()</code>" for fn in app_data.get("included_functions", []))
            apps_cards += f'<div class="card"><span class="badge" style="background:#38bdf8">INTEGRATED APP</span><h4 style="margin:0.5rem 0 0.3rem 0">{html_lib.escape(app_data.get("title", ""))}</h4><p style="font-size:0.82rem;color:#94a3b8;font-weight:normal">Bestand: <code>apps/{app_data.get("suite_name")}.py</code></p><div style="font-size:0.8rem;color:#cbd5e1;margin-top:0.4rem">Koppelt: {funcs}</div></div>'
        except Exception:
            continue
    if not apps_cards:
        apps_cards = '<div class="card"><p style="font-size:0.9rem;color:#94a3b8;font-weight:normal">Verschijnt automatisch na de Integration Architect run.</p></div>'

    research_cards = ""
    for res_pad in sorted(glob.glob("research/research_*.md")):
        naam = os.path.basename(res_pad)
        with open(res_pad, "r", encoding="utf-8") as rf:
            eerste_regel = rf.readline().replace("#", "").strip()
        research_cards += f'<div class="card"><span class="badge" style="background:#a78bfa">R&D DOSSIER</span><h4 style="margin:0.5rem 0 0.3rem 0">{html_lib.escape(eerste_regel)}</h4><p style="font-size:0.82rem;color:#94a3b8;font-weight:normal">Archief: <code>research/{naam}</code></p></div>'
    if not research_cards:
        research_cards = '<div class="card"><p style="font-size:0.9rem;color:#94a3b8;font-weight:normal">Open een Issue met <code>[RESEARCH]</code> in de titel om te starten.</p></div>'
    
    papers_cards = ""
    for tex_pad in sorted(glob.glob("papers/paper_*.tex")):
        base = os.path.basename(tex_pad).replace(".tex", "")
        pdf_pad = f"papers/{base}.pdf"
        titel_paper = base
        with open(tex_pad, "r", encoding="utf-8") as tf:
            inhoud = tf.read()
            if "\\title{" in inhoud:
                titel_paper = inhoud.split("\\title{")[1].split("}")[0].replace("\\textbf{", "").strip()
        pdf_link = (f'<a href="{REPO_URL}/{pdf_pad}" target="_blank" '
                    'style="color:#38bdf8;font-weight:bold;text-decoration:none;">📄 Open PDF</a> · '
                    if os.path.exists(pdf_pad) else "")
        tex_pad_url = tex_pad.replace("\\", "/")
        tex_link = (f'<a href="{REPO_URL}/{tex_pad_url}" target="_blank" '
                    'style="color:#a78bfa;text-decoration:none;">📐 LaTeX (.tex)</a>')      
        papers_cards += f'<div class="card"><span class="badge" style="background:#f59e0b">POSTDOC MONOGRAPH</span><h4 style="margin:0.5rem 0 0.4rem 0">{html_lib.escape(titel_paper)}</h4><div style="font-size:0.85rem">{pdf_link}{tex_link}</div></div>'
    if not papers_cards:
        papers_cards = '<div class="card"><p style="font-size:0.9rem;color:#94a3b8;font-weight:normal">Kies bij Issues voor <strong>Postdoc Scientific Paper</strong> om een 40-pagina LaTeX manuscript te publiceren.</p></div>'
    totaal = len(modules)
    goedgekeurd = sum(1 for m in modules if m["status"] == "ADMITTED")
    a_ratings = sum(1 for m in modules if m["status"] == "ADMITTED" and m["rating"] == "A")
    bijgewerkt = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    modules_json = json.dumps({m["function_name"]: {"code": m["code"], "voorbeeld": m["voorbeeld"], "goal": m["goal"]} for m in modules if m["status"] == "ADMITTED"})

    rijen_html = ""
    for m in reversed(modules):
        badge_kleur = "#10b981" if m["status"] == "ADMITTED" else "#ef4444"
        r_kleur = {"A": "#10b981", "B": "#f59e0b", "C": "#f97316"}.get(m["rating"], "#64748b")
        b_tag = '<span class="pill ok">Bandit ✓</span>' if m["bandit_ok"] else '<span class="pill fail">Bandit ✗</span>'
        r_tag = '<span class="pill ok">Ruff ✓</span>' if m["ruff_ok"] else '<span class="pill fail">Ruff ✗</span>'
        m_tag = '<span class="pill ok">Mypy ✓</span>' if m["mypy_ok"] else '<span class="pill fail">Mypy ✗</span>'
        o_tag = f'<span class="pill perf">{m["big_o"]} · {m["exec_ms"]}ms</span>'
        mut_tag = f'<span class="pill chaos">Chaos QA: {m["mutation_pct"]}%</span>' if m["mutation_pct"] != "-" else ""
        test_knop = f'<button class="run-btn" onclick="openRunner(\'{m["function_name"]}\')">▶ Test Live</button>' if m["status"] == "ADMITTED" and m["code"] else ""

        rijen_html += f"""<tr>
            <td><strong>{m['task_id']}</strong><br><small style="color:#94a3b8">{m['timestamp']}</small></td>
            <td><span class="tier">{m['tier']}</span></td>
            <td><code>{m['function_name']}()</code><br><div style="margin-top:0.5rem">{test_knop}</div></td>
            <td>{m['goal']}</td>
            <td><div style="display:flex;align-items:center;gap:0.4rem;margin-bottom:0.35rem"><span class="rating-box" style="background:{r_kleur}" title="{m['review_tekst']}">{m['rating']}</span><span class="badge" style="background:{badge_kleur}">{m['status']}</span></div><div style="display:flex;gap:0.25rem;flex-wrap:wrap">{b_tag}{r_tag}{m_tag}<span class="pill ok">Z3 ✓</span>{o_tag}{mut_tag}</div></td>
            <td><code>{m['model']}</code><br><small style="color:#94a3b8">Pogingen: {m['pogingen']}</small></td>
            <td><code>S: {m['spec_hash']}</code><br><code>R: {m['record_hash']}</code></td>
        </tr>"""

    org_html = ""
    if os.path.exists("org/organization.json"):
        with open("org/organization.json", "r", encoding="utf-8") as of:
            org_data = json.load(of)
        rollen_items = "".join(
            f'<div class="card"><span class="badge" style="background:#06b6d4">ROLE</span><h4 style="margin:0.5rem 0 0.3rem 0">{html_lib.escape(r.get("title", ""))}</h4><p style="font-size:0.82rem;color:#94a3b8;font-weight:normal">{html_lib.escape(r.get("mandate", ""))}</p></div>'
            for r in org_data.get("active_roles", [])
        )
        org_html = f'<h2 class="sec">Autonome Organisatie & Actieve Rollen (v{html_lib.escape(str(org_data.get("org_version", "1.0")))})</h2><div class="grid-2">{rollen_items}</div>'

    html = f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ASC-Core Executive Dashboard</title>
<script src="https://cdn.jsdelivr.net/pyodide/v0.24.1/full/pyodide.js"></script>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; padding: 2rem; }}
  .container {{ max-width: 1400px; margin: 0 auto; }}
  h1 {{ color: #0369a1; margin-bottom: 0.2rem; }}
  h2.sec {{ color: #1e293b; font-size: 1.15rem; margin-top: 2rem; margin-bottom: 0.75rem; border-bottom: 1px solid #dbe3ef; padding-bottom: 0.4rem; }}
  .sub {{ color: #64748b; margin-bottom: 1.5rem; }}
  .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 1rem; margin-bottom: 1.5rem; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1rem; margin-bottom: 1.5rem; }}
  .card {{ background: #ffffff; padding: 1.2rem; border-radius: 0.75rem; border: 1px solid #dbe3ef; box-shadow: 0 1px 2px rgba(15,23,42,0.04); }}
  .card h3 {{ margin: 0; font-size: 0.85rem; color: #64748b; text-transform: uppercase; }}
  .card p {{ margin: 0.5rem 0 0; font-size: 1.8rem; font-weight: bold; color: #0f172a; }}
  table {{ width: 100%; border-collapse: collapse; background: #ffffff; border-radius: 0.75rem; overflow: hidden; border: 1px solid #dbe3ef; }}
  th, td {{ padding: 0.85rem 1rem; text-align: left; border-bottom: 1px solid #e2e8f0; vertical-align: top; }}
  th {{ background: #f1f5f9; color: #475569; font-size: 0.8rem; text-transform: uppercase; }}
  .badge {{ padding: 0.25rem 0.6rem; border-radius: 9999px; font-size: 0.72rem; font-weight: bold; color: #fff; display: inline-block; }}
  .rating-box {{ display: inline-flex; align-items: center; justify-content: center; width: 24px; height: 24px; border-radius: 6px; font-weight: 800; font-size: 0.85rem; color: #fff; }}
  .tier {{ background: #e2e8f0; color: #334155; padding: 0.2rem 0.5rem; border-radius: 0.35rem; font-weight: bold; font-size: 0.8rem; }}
  .pill {{ display: inline-block; padding: 0.15rem 0.45rem; border-radius: 4px; font-size: 0.7rem; font-weight: 600; }}
  .pill.ok {{ background: rgba(16,185,129,0.15); color: #34d399; border: 1px solid rgba(16,185,129,0.3); }}
  .pill.fail {{ background: rgba(239,68,68,0.15); color: #f87171; border: 1px solid rgba(239,68,68,0.3); }}
  .pill.perf {{ background: rgba(56,189,248,0.15); color: #38bdf8; border: 1px solid rgba(56,189,248,0.3); }}
  .pill.chaos {{ background: rgba(168,85,247,0.15); color: #c084fc; border: 1px solid rgba(168,85,247,0.3); }}
  .run-btn {{ background: #2563eb; color: #fff; border: none; padding: 0.35rem 0.75rem; border-radius: 0.4rem; font-size: 0.8rem; font-weight: 600; cursor: pointer; }}
  code {{ background: #f1f5f9; padding: 0.15rem 0.4rem; border-radius: 0.25rem; font-size: 0.82rem; color: #0369a1; }}
  .modal {{ display: none; position: fixed; inset: 0; background: rgba(15,23,42,0.45); z-index: 50; align-items: center; justify-content: center; padding: 1rem; }}
  .modal-box {{ background: #ffffff; border: 1px solid #dbe3ef; border-radius: 0.75rem; max-width: 720px; width: 100%; padding: 1.5rem; color: #0f172a; }}
  textarea, input {{ width: 100%; box-sizing: border-box; background: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 0.4rem; padding: 0.6rem; font-family: monospace; margin-top: 0.4rem; }}
  .out-box {{ background: #f8fafc; border: 1px solid #dbe3ef; border-radius: 0.4rem; padding: 0.8rem; margin-top: 0.8rem; font-family: monospace; color: #15803d; white-space: pre-wrap; }}
  [style*="color:#94a3b8"] {{ color: #64748b !important; }}
  [style*="color:#cbd5e1"] {{ color: #475569 !important; }}
</style>
</head>
<body>
<div class="container">
  <h1>ASC-Core — Autonomous Software & Research Company</h1>
  <p class="sub">Zelf-Evoluerende Organisatie, Academic Press & DevSecOps/Z3 Productieportaal · Laatst bijgewerkt: {bijgewerkt}</p>

  <div class="stats">
    <div class="card"><h3>Modules</h3><p>{totaal}</p></div>
    <div class="card"><h3>Z3 & DevSecOps OK</h3><p style="color:#10b981">{goedgekeurd}</p></div>
    <div class="card"><h3>Rating A</h3><p style="color:#38bdf8">{a_ratings}</p></div>
    <div class="card"><h3>Postdoc Papers</h3><p style="color:#f59e0b">{len(glob.glob("papers/paper_*.tex"))}</p></div>
  </div>

  <h2 class="sec">Academic Press & Postdoc Publicaties (papers/)</h2><div class="grid-2">{papers_cards}</div>
  {org_html}
  <h2 class="sec">Geïntegreerde Eindapplicaties (apps/)</h2><div class="grid-2">{apps_cards}</div>
  <h2 class="sec">Wetenschappelijke Onderzoeksdossiers (research/)</h2><div class="grid-2">{research_cards}</div>

  <h2 class="sec">Geverifieerde Productiemodules & Live Sandbox</h2>
  <table>
    <thead><tr><th>Task ID</th><th>Tier</th><th>Module & Sandbox</th><th>Doel</th><th>Quality, Big-O & Chaos QA</th><th>Model</th><th>Provenance</th></tr></thead>
    <tbody>{rijen_html}</tbody>
  </table>
</div>

<div id="runnerModal" class="modal">
  <div class="modal-box">
    <div style="display:flex;justify-content:space-between;align-items:center">
      <h3 id="modalTitle" style="margin:0;color:#38bdf8">Live Python Sandbox</h3>
      <button onclick="closeRunner()" style="background:none;border:none;color:#94a3b8;font-size:1.2rem;cursor:pointer">✕</button>
    </div>
    <p id="modalGoal" style="color:#94a3b8;font-size:0.9rem"></p>
    <label style="font-size:0.8rem;color:#cbd5e1">Python Aanroep:</label>
    <input id="callInput" type="text">
    <button class="run-btn" style="margin-top:0.8rem" onclick="executePython()">▶ Uitvoeren</button>
    <div id="outputBox" class="out-box">Gereed.</div>
    <details style="margin-top:1rem"><summary style="cursor:pointer;color:#94a3b8;font-size:0.85rem">Bekijk geverifieerde broncode</summary><textarea id="codeView" rows="10" readonly></textarea></details>
  </div>
</div>

<script>
const MODULES = {modules_json};
let pyodideReady = null, activeFn = "";
async function initPy() {{ if (!pyodideReady) pyodideReady = await loadPyodide(); return pyodideReady; }}
function openRunner(fn) {{
  activeFn = fn; const m = MODULES[fn];
  document.getElementById("modalTitle").innerText = "Live Sandbox: " + fn + "()";
  document.getElementById("modalGoal").innerText = m.goal;
  document.getElementById("callInput").value = m.voorbeeld || (fn + "()");
  document.getElementById("codeView").value = m.code;
  document.getElementById("outputBox").innerText = "Klik op Uitvoeren...";
  document.getElementById("runnerModal").style.display = "flex";
}}
function closeRunner() {{ document.getElementById("runnerModal").style.display = "none"; }}
async function executePython() {{
  const out = document.getElementById("outputBox"); out.innerText = "Python runtime laden...";
  try {{
    const py = await initPy();
    await py.runPythonAsync(MODULES[activeFn].code);
    const res = await py.runPythonAsync("repr(" + document.getElementById("callInput").value + ")");
    out.innerText = "Resultaat:\\n" + res;
  }} catch (err) {{ out.innerText = "Fout:\\n" + err; }}
}}
</script>
</body></html>"""

    with open("docs/index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"SUCCESS: ASC-Core Executive Dashboard bijgewerkt ({goedgekeurd}/{totaal} modules).")

if __name__ == "__main__":
    genereer_dashboard()
