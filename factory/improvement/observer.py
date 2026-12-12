"""
ASC-Core — Observer (P5: zelfmonitoring)

Leest metrics, detecteert patronen, schrijft analysis.json.
Draait na elke batch. Geen AI, puur statistiek.
"""
from __future__ import annotations

import glob
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def _latest_batch() -> dict | None:
    files = sorted(glob.glob("metrics/batch_*.json"))
    if not files:
        return None
    return json.loads(Path(files[-1]).read_text())


def _provider_stats() -> dict:
    """Lees reputatie-data en bereken per provider de succes-rate."""
    rep_path = Path("metrics/reputation.json")
    if not rep_path.exists():
        return {}
    rep = json.loads(rep_path.read_text())
    stats = {}
    for key, s in rep.items():
        provider, task = key.split("|", 1)
        total = s["ok"] + s["fail"]
        stats.setdefault(provider, {"ok": 0, "fail": 0, "total": 0, "rate": 0.0})
        stats[provider]["ok"] += s["ok"]
        stats[provider]["fail"] += s["fail"]
        stats[provider]["total"] += total
    for p in stats:
        if stats[p]["total"] > 0:
            stats[p]["rate"] = round(stats[p]["ok"] / stats[p]["total"], 2)
    return stats


def observe() -> dict:
    """Analyseer de laatste batch en schrijf analysis.json."""
    batch = _latest_batch()
    if not batch:
        return {"error": "geen batch-metrics"}

    # Per-spec analyse
    results = batch["results"]
    statuses = Counter(r["status"] for r in results)
    failed = [r for r in results if r["status"] != "ok"]
    gate_failures = Counter()
    for r in failed:
        for gate in r.get("failed_gates", []):
            gate_failures[gate] += 1

    # Provider-analyse
    providers = _provider_stats()

    # Patronen
    patterns = []
    if statuses.get("g0_failed", 0) > 0:
        patterns.append({
            "type": "g0_failures",
            "count": statuses["g0_failed"],
            "recommendation": "Run spec_fixer of auto_fixer",
        })
    if statuses.get("escalate", 0) > 0:
        patterns.append({
            "type": "escalations",
            "count": statuses["escalate"],
            "recommendation": "Analyseer per module; mogelijk spec_refiner nodig",
        })
    for gate, count in gate_failures.most_common(3):
        patterns.append({
            "type": f"gate_{gate}_failures",
            "count": count,
            "recommendation": f"Onderzoek waarom {gate} faalt",
        })
    for p, s in providers.items():
        if s["rate"] < 0.5 and s["total"] >= 3:
            patterns.append({
                "type": f"provider_{p}_failing",
                "rate": s["rate"],
                "recommendation": f"Provider {p} faalt vaak; overweeg exclude",
            })

    analysis = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "batch_file": str(sorted(glob.glob("metrics/batch_*.json"))[-1]),
        "summary": {
            "total": batch["total"],
            "ok": batch["ok"],
            "escalate": batch["escalate"],
            "g0_failed": batch["g0_failed"],
            "no_code": batch["no_code"],
            "crashed": batch["crashed"],
            "success_rate": round(batch["ok"] / batch["total"], 2) if batch["total"] > 0 else 0,
        },
        "gate_failures": dict(gate_failures),
        "providers": providers,
        "patterns": patterns,
        "recommendations": [p["recommendation"] for p in patterns],
    }

    out = Path("metrics/analysis.json")
    out.write_text(json.dumps(analysis, indent=2, ensure_ascii=False))

    return analysis


if __name__ == "__main__":
    analysis = observe()
    if "error" in analysis:
        print(f"FOUT: {analysis['error']}")
    else:
        s = analysis["summary"]
        print(f"=== Observer-analyse ===")
        print(f"  Succes-rate: {s['success_rate']*100:.1f}% ({s['ok']}/{s['total']})")
        print(f"  Patronen:    {len(analysis['patterns'])}")
        for p in analysis["patterns"]:
            print(f"    - [{p['type']}] {p['recommendation']}")
        print(f"\n  Analyse: {Path('metrics/analysis.json')}")
