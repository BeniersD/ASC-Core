import os
import glob
import json
from datetime import datetime, timezone

def genereer_dashboard():
    os.makedirs("docs", exist_ok=True)
    modules = []

    for spec_pad in sorted(glob.glob("specs/*.json")):
        with open(spec_pad, "r", encoding="utf-8") as f:
            spec = json.load(f)
        tid = spec.get("task_id")
        audit_pad = f"provenance/{tid}_audit.json"
        if not os.path.exists(audit_pad):
            continue
        with open(audit_pad, "r", encoding="utf-8") as f:
            audit = json.load(f)

        laatste_poging = audit["attempts"][-1] if audit.get("attempts") else {}
        modules.append({
            "task_id": tid,
            "function_name": spec.get("function_name", "-"),
            "tier": spec.get("criticality_tier", "S2"),
            "goal": spec.get("goal", ""),
            "status": audit.get("release_decision", "UNKNOWN"),
            "model": laatste_poging.get("model", "-"),
            "pogingen": len(audit.get("attempts", [])),
            "spec_hash": audit.get("spec_hash", "")[:16] + "...",
            "record_hash": audit.get("record_hash", "")[:16] + "...",
            "timestamp": audit.get("timestamp", "")[:19].replace("T", " ") + " UTC"
        })

    totaal = len(modules)
    goedgekeurd = sum(1 for m in modules if m["status"] == "ADMITTED")
    bijgewerkt = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    rijen_html = ""
    for m in reversed(modules):
        badge_kleur = "#10b981" if m["status"] == "ADMITTED" else "#ef4444"
        rijen_html += f"""
        <tr>
            <td><strong>{m['task_id']}</strong><br><small style="color:#94a3b8">{m['timestamp']}</small></td>
            <td><span class="tier">{m['tier']}</span></td>
            <td><code>{m['function_name']}()</code></td>
            <td>{m['goal']}</td>
            <td><span class="badge" style="background:{badge_kleur}">{m['status']}</span></td>
            <td><code>{m['model']}</code><br><small style="color:#94a3b8">Pogingen: {m['pogingen']}</small></td>
            <td><code title="Spec Hash">S: {m['spec_hash']}</code><br><code title="Record Hash">R: {m['record_hash']}</code></td>
        </tr>
        """

    html = f"""<!DOCTYPE html>
<html lang="nl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>METIS Autonomous Software Factory</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 2rem; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 1.5rem; margin-bottom: 2rem; flex-wrap: wrap; gap: 1rem; }}
        h1 {{ margin: 0; font-size: 1.8rem; color: #38bdf8; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 2rem; }}
        .card {{ background: #1e293b; padding: 1.25rem; border-radius: 0.75rem; border: 1px solid #334155; }}
        .card h3 {{ margin: 0 0 0.5rem 0; font-size: 0.85rem; color: #94a3b8; text-transform: uppercase; }}
        .card p {{ margin: 0; font-size: 1.8rem; font-weight: bold; color: #f8fafc; }}
        table {{ width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 0.75rem; overflow: hidden; }}
        th, td {{ padding: 1rem; text-align: left; border-bottom: 1px solid #334155; font-size: 0.9rem; }}
        th {{ background: #020617; color: #94a3b8; font-weight: 600; text-transform: uppercase; font-size: 0.75rem; }}
        code {{ background: #0f172a; padding: 0.2rem 0.4rem; border-radius: 0.25rem; color: #7dd3fc; font-size: 0.8rem; }}
        .badge {{ padding: 0.25rem 0.6rem; border-radius: 999px; font-size: 0.75rem; font-weight: bold; color: #020617; }}
        .tier {{ background: #334155; color: #e2e8f0; padding: 0.2rem 0.5rem; border-radius: 0.35rem; font-weight: bold; font-size: 0.8rem; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>METIS Autonomous Software Factory</h1>
                <p style="color:#94a3b8; margin:0.3rem 0 0 0;">Verified Generation–Verification–Provenance Loop (24/7 Cloud)</p>
            </div>
            <div style="color:#94a3b8; font-size:0.85rem;">Laatste update: <strong>{bijgewerkt}</strong></div>
        </header>

        <div class="stats">
            <div class="card"><h3>Geverifieerde Releases</h3><p style="color:#10b981">{goedgekeurd} / {totaal}</p></div>
            <div class="card"><h3>Formele Solver</h3><p>Z3 Theorem Prover</p></div>
            <div class="card"><h3>AI Router</h3><p>4-Provider Failover</p></div>
            <div class="card"><h3>Governance</h3><p>PR + SHA-256 Audit</p></div>
        </div>

        <table>
            <thead>
                <tr>
                    <th>Taak ID</th>
                    <th>Tier</th>
                    <th>Functie</th>
                    <th>Specificatie Doel</th>
                    <th>Gate Besluit</th>
                    <th>Generator Model</th>
                    <th>Provenance Hashes</th>
                </tr>
            </thead>
            <tbody>
                {rijen_html}
            </tbody>
        </table>
    </div>
</body>
</html>
"""
    with open("docs/index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("SUCCESS: Dashboard gegenereerd op docs/index.html")

if __name__ == "__main__":
    genereer_dashboard()
