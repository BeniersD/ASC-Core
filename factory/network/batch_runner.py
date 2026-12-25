"""
ASC-Core — Batch Runner
Draait alle specs door de kernel, met G0-check vooraf.
"""
from __future__ import annotations

import glob
import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from factory.network.review_loop import convergeer
from factory.roles.chaos_qa import ChaosQARole
from factory.roles.engineer import EngineerRole
from factory.roles.reviewer import ReviewerRole
from factory.roles.verifier import VerifierRole
from factory.spec_schema import SpecValidationError, validate_file


@dataclass
class BatchResult:
    spec_path: str
    task_id: str
    status: str
    iterations: int = 0
    error: str = ""
    models_used: list[str] = field(default_factory=list)
    failed_gates: list[str] = field(default_factory=list)
    last_feedback: str = ""


def _run_one(spec_path: str, max_it: int, prefer_provider: str | None = None) -> BatchResult:
    task_id = Path(spec_path).stem

    # Auto-fix: criticality_tier als het ontbreekt (voorkomt race met auto_fixer)
    import json as _json
    from pathlib import Path as _Path
    try:
        raw = _json.loads(_Path(spec_path).read_text())
        if raw.get("criticality_tier") not in ("S0", "S1", "S2", "S3"):
            raw["criticality_tier"] = "S2"
            _Path(spec_path).write_text(_json.dumps(raw, indent=2, ensure_ascii=False))
            print(f"[batch_runner] {task_id}: criticality_tier=S2 toegevoegd")
    except Exception:
        pass

    try:
        spec = validate_file(spec_path)
    except SpecValidationError as e:
        return BatchResult(spec_path, task_id, "g0_failed", error=str(e)[:200])

    spec_dict = {
        "task_id": spec.task_id, "version": spec.version,
        "criticality_tier": spec.criticality_tier,
        "function_name": spec.function_name, "goal": spec.goal,
        "constraints": list(spec.constraints),
        "verification_assertions": list(spec.verification_assertions),
    }

    code_path = f"src/{spec.function_name}.py"
    if not os.path.exists(code_path):
        return BatchResult(spec_path, task_id, "no_code",
                           error=f"src/{spec.function_name}.py ontbreekt")

    existing_code = Path(code_path).read_text() if os.path.exists(code_path) else None
    try:
        result = convergeer(
            spec_dict,
            EngineerRole(), VerifierRole(), ReviewerRole(),
            chaos=ChaosQARole(),
            max_iteraties=max_it,
            prefer_provider=prefer_provider,
            existing_code=existing_code,
        )
        if result.status.value == "ok" and result.code:
            src_path = Path(f"src/{spec.function_name}.py")
            src_path.parent.mkdir(exist_ok=True)
            src_path.write_text(result.code + "\n", encoding="utf-8")
            # Update canonical audit (dashboard + knowledge_graph lezen hier)
            audit_canonical = Path(f"provenance/{spec.task_id}_audit.json")
            audit_canonical.write_text(json.dumps({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "task_id": spec.task_id,
                "criticality_tier": spec.criticality_tier,
                "spec_file": spec_path,
                "release_decision": "ADMITTED",
                "quality_gate": result.audit.get("quality_gate", {}),
                "record_hash": result.audit.get("final_code_hash", ""),
                "loop": result.audit,
            }, indent=2))
    except Exception as e:
        return BatchResult(spec_path, task_id, "crashed", error=str(e)[:300])

    models = [it.get("engineer_model", "") for it in result.audit.get("iterations", [])]

    # Verzamel gefaalde gates + laatste feedback
    failed_gates = []
    last_fb = ""
    for it in result.audit.get("iterations", []):
        for label, key in [("V", "verifier_feedback"), ("C", "chaos_feedback"), ("R", "reviewer_feedback")]:
            for fb in it.get(key, []):
                gate = fb.get("gate", "?")
                failed_gates.append(gate)
                last_fb = f"[{gate}] {fb.get('reason', '')[:100]}"

    # Schrijf audit naar provenance/archive/ (Regel 3)
    os.makedirs("provenance/archive", exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    audit_path = Path(f"provenance/archive/{task_id}_{ts}_batch.json")
    audit_path.write_text(json.dumps({
        "spec_path": spec_path, "task_id": task_id,
        "status": result.status.value, "loop": result.audit,
    }, indent=2))

    return BatchResult(
        spec_path=spec_path, task_id=task_id,
        status=result.status.value,
        iterations=result.iterations,
        models_used=models,
        failed_gates=list(dict.fromkeys(failed_gates)),
        last_feedback=last_fb,
    )


def run_batch(
    only: list[str] | None = None,
    max_it: int = 2,
    limit: int | None = None,
    prefer_provider: str | None = None,
) -> dict:
    specs = sorted(glob.glob("specs/*.json"))
    if only:
        specs = [s for s in specs if any(o in s for o in only)]
    if limit:
        specs = specs[:limit]

    print(f"=== Batch: {len(specs)} specs (max {max_it} iteraties) ===")
    results: list[BatchResult] = []

    for i, sp in enumerate(specs, 1):
        print(f"\n[{i}/{len(specs)}] {sp}")
        r = _run_one(sp, max_it, prefer_provider=prefer_provider)
        results.append(r)
        if r.status == "g0_failed":
            print(f"  SKIP (G0): {r.error}")
        elif r.status == "no_code":
            print(f"  SKIP: {r.error}")
        else:
            print(f"  {r.status} ({r.iterations} iter)")

    summary = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total": len(results),
        "ok": sum(1 for r in results if r.status == "ok"),
        "escalate": sum(1 for r in results if r.status == "escalate"),
        "g0_failed": sum(1 for r in results if r.status == "g0_failed"),
        "no_code": sum(1 for r in results if r.status == "no_code"),
        "crashed": sum(1 for r in results if r.status == "crashed"),
        "results": [asdict(r) for r in results],
    }

    Path("metrics").mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    Path(f"metrics/batch_{ts}.json").write_text(json.dumps(summary, indent=2))

    print(f"\n=== SAMENVATTING ===")
    print(f"  OK:        {summary['ok']}/{summary['total']}")
    print(f"  Escalate:  {summary['escalate']}/{summary['total']}")
    print(f"  G0-fail:   {summary['g0_failed']}/{summary['total']}")
    print(f"  No-code:   {summary['no_code']}/{summary['total']}")
    print(f"  Crashed:   {summary['crashed']}/{summary['total']}")

    return summary


if __name__ == "__main__":
    import sys
    only = None
    limit = None
    max_it = 2
    for arg in sys.argv[1:]:
        if arg.startswith("--only="):
            only = arg.split("=", 1)[1].split(",")
        elif arg.startswith("--limit="):
            limit = int(arg.split("=", 1)[1])
        elif arg.startswith("--max-iter="):
            max_it = int(arg.split("=", 1)[1])
    run_batch(only=only, max_it=max_it, limit=limit)
