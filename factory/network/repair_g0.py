"""
ASC-Core — G0 Repair (mechanisch, geen AI)
Lost alle mechanisch-oplosbare G0-fails op:
1. criticality_tier ontbreekt -> voeg "S2" toe
2. try-blokken met alleen asserts -> strip, behoud asserts
3. Rapporteer wat niet op te lossen is
"""
from __future__ import annotations

import glob
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from factory.spec_schema import SpecValidationError, validate_spec


def _extract_asserts_from_try(text: str) -> list[str]:
    """Als try-blok alleen asserts bevat, retourneer die."""
    lines = text.splitlines()
    asserts = []
    in_try = False
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if s == "try:":
            in_try = True
            continue
        if in_try and s.startswith("except"):
            break
        if in_try and s.startswith("assert "):
            asserts.append(s)
        elif in_try:
            return []  # andere code in try -> niet veilig
    return asserts


def repair_spec(raw: dict) -> tuple[dict, list[str], list[str]]:
    repaired = json.loads(json.dumps(raw))  # deep copy
    fixes = []
    flags = []

    # Fix 1: criticality_tier
    if "criticality_tier" not in repaired or repaired["criticality_tier"] not in ("S0", "S1", "S2", "S3"):
        repaired["criticality_tier"] = "S2"
        fixes.append("criticality_tier=S2")

    # Fix 2: try-blokken
    assertions = repaired.get("verification_assertions", [])
    if isinstance(assertions, list):
        new_assertions = []
        for a in assertions:
            if not isinstance(a, str):
                flags.append(f"assertion niet-string: {type(a).__name__}")
                continue
            s = a.strip()
            if s.startswith("try:"):
                extracted = _extract_asserts_from_try(a)
                if extracted:
                    new_assertions.extend(extracted)
                    fixes.append(f"try-block -> {len(extracted)} asserts")
                else:
                    flags.append("try-block met niet-assert code")
            else:
                new_assertions.append(a)
        repaired["verification_assertions"] = new_assertions

    # Check 3: assertions zonder 'assert ' prefix
    cleaned = []
    for a in repaired.get("verification_assertions", []):
        s = a.strip() if isinstance(a, str) else ""
        if not s.startswith("assert "):
            flags.append(f"geen 'assert '-prefix: {s[:60]}")
            cleaned.append(a)
        else:
            cleaned.append(a)
    repaired["verification_assertions"] = cleaned

    # Check 4: aantal assertions
    if len(cleaned) < 4:
        flags.append(f"te weinig assertions ({len(cleaned)}) — spec_refiner nodig")

    return repaired, fixes, flags


def repair_file(path: str, dry_run: bool = False) -> dict:
    task_id = Path(path).stem
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # Is al OK?
    try:
        validate_spec(raw)
        return {"task_id": task_id, "status": "already_ok"}
    except SpecValidationError:
        pass

    # Repareer
    repaired, fixes, flags = repair_spec(raw)

    # Valideer
    try:
        validate_spec(repaired)
        g0_ok = True
    except SpecValidationError as e:
        g0_ok = False
        flags.append(f"nog steeds G0-fail: {e}")

    result = {
        "task_id": task_id,
        "status": "repaired" if (g0_ok and not flags) else ("partial" if g0_ok else "failed"),
        "fixes": fixes,
        "flags": flags,
    }

    if g0_ok and not flags and not dry_run:
        # Backup + schrijf
        archive = Path("specs/archive")
        archive.mkdir(exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = archive / f"{task_id}_{ts}_pre_g0repair.json"
        backup.write_text(Path(path).read_text())
        Path(path).write_text(json.dumps(repaired, indent=2, ensure_ascii=False))
        result["backup"] = str(backup)

    return result


def main():
    import sys
    dry = "--dry" in sys.argv
    specs = sorted(glob.glob("specs/*.json"))

    print(f"=== G0 repair ({'dry' if dry else 'live'}): {len(specs)} specs ===\n")
    counts = {"already_ok": 0, "repaired": 0, "partial": 0, "failed": 0}

    for path in specs:
        r = repair_file(path, dry_run=dry)
        counts[r["status"]] = counts.get(r["status"], 0) + 1
        if r["status"] == "already_ok":
            continue
        print(f"{r['task_id']}: {r['status']}")
        for f in r.get("fixes", []):
            print(f"  + {f}")
        for f in r.get("flags", []):
            print(f"  ! {f}")

    print(f"\n=== SAMENVATTING ===")
    for k, v in counts.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
