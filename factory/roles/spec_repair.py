"""
ASC-Core — Spec Repair Role (Regel 3, 9)

Repareert een spec die G0 faalt. Deterministisch waar mogelijk, flag waar niet.
Archiveert de oude spec vóór overschrijven (Regel 3).
"""
from __future__ import annotations

import copy
import json
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from factory.spec_schema import SpecValidationError, validate_spec


@dataclass
class RepairResult:
    task_id: str
    original_ok: bool
    original_error: str | None
    repaired_ok: bool
    repaired_error: str | None
    actions: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    backup_path: str | None = None


_TASK_ID_RE = re.compile(r"^(issue|task)_\d+$")


def _extract_asserts_from_try(text: str) -> list[str] | None:
    """Als het try-block alleen 'assert'-regels bevat, retourneer die.
    Retourneert None als er andere code in zit (dan niet veilig te strippen)."""
    lines = text.splitlines()
    asserts: list[str] = []
    in_try = False
    saw_non_assert = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped == "try:":
            in_try = True
            continue
        if in_try and stripped.startswith("except"):
            break
        if in_try and stripped.startswith("assert "):
            asserts.append(stripped)
        elif in_try:
            saw_non_assert = True
            break
    if saw_non_assert or not asserts:
        return None
    return asserts


def repair_spec_dict(raw: dict[str, Any]) -> tuple[dict[str, Any], list[str], list[str]]:
    """Retourneert (repaired, actions, flags)."""
    repaired = copy.deepcopy(raw)
    actions: list[str] = []
    flags: list[str] = []

    # Fix 1 — criticality_tier
    tier = repaired.get("criticality_tier")
    if not tier or not isinstance(tier, str) or tier not in ("S0", "S1", "S2", "S3"):
        repaired["criticality_tier"] = "S2"
        actions.append("criticality_tier -> S2 (was ontbrekend/ongeldig)")

    # Fix 2 — task_id pattern (niet automatisch fixbaar, alleen flaggen)
    tid = repaired.get("task_id", "")
    if not isinstance(tid, str) or not _TASK_ID_RE.match(tid):
        flags.append(f"task_id '{tid}' matcht niet ^(issue|task)_\\d+$ — handmatig fixen")

    # Fix 3 — assertions
    assertions = repaired.get("verification_assertions", [])
    if not isinstance(assertions, list):
        flags.append("verification_assertions is geen lijst — handmatig fixen")
        return repaired, actions, flags

    new_assertions: list[str] = []
    for i, a in enumerate(assertions):
        if not isinstance(a, str):
            flags.append(f"assertion[{i}] is geen string — overgeslagen")
            continue
        stripped = a.strip()
        if stripped.startswith("try:"):
            extracted = _extract_asserts_from_try(a)
            if extracted:
                new_assertions.extend(extracted)
                actions.append(f"assertion[{i}]: {len(extracted)} asserts uit try-block gehaald")
            else:
                new_assertions.append(a)
                flags.append(f"assertion[{i}] try-block bevat andere code — handmatig")
        elif not stripped.startswith("assert "):
            new_assertions.append(a)
            flags.append(f"assertion[{i}] mist 'assert ' prefix — handmatig")
        else:
            new_assertions.append(a)

    repaired["verification_assertions"] = new_assertions

    # Fix 4 — aantal assertions
    if len(new_assertions) < 4:
        flags.append(f"te weinig assertions ({len(new_assertions)} < 4) — handmatig")

    return repaired, actions, flags


def _backup(spec_path: str, task_id: str) -> str:
    archive_dir = "specs/archive"
    os.makedirs(archive_dir, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = os.path.join(archive_dir, f"{task_id}_{timestamp}.json")
    with open(spec_path, "r", encoding="utf-8") as src:
        content = src.read()
    with open(backup_path, "w", encoding="utf-8") as dst:
        dst.write(content)
    return backup_path


def repair_file(spec_path: str, dry_run: bool = False) -> RepairResult:
    """Repareert één spec-bestand. Schrijft alleen als alle flags leeg zijn."""
    with open(spec_path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    task_id = raw.get("task_id", os.path.basename(spec_path))

    try:
        validate_spec(raw)
        return RepairResult(
            task_id=task_id, original_ok=True, original_error=None,
            repaired_ok=True, repaired_error=None,
        )
    except SpecValidationError as e:
        original_error = str(e)

    repaired, actions, flags = repair_spec_dict(raw)

    try:
        validate_spec(repaired)
        repaired_ok, repaired_error = True, None
    except SpecValidationError as e:
        repaired_ok, repaired_error = False, str(e)

    backup_path = None
    if repaired_ok and not flags and not dry_run:
        backup_path = _backup(spec_path, task_id)
        with open(spec_path, "w", encoding="utf-8") as f:
            json.dump(repaired, f, indent=2, ensure_ascii=False)

    return RepairResult(
        task_id=task_id, original_ok=False, original_error=original_error,
        repaired_ok=repaired_ok, repaired_error=repaired_error,
        actions=actions, flags=flags, backup_path=backup_path,
    )


def repair_all(dry_run: bool = False) -> list[RepairResult]:
    import glob
    results = []
    for path in sorted(glob.glob("specs/*.json")):
        results.append(repair_file(path, dry_run=dry_run))
    return results


if __name__ == "__main__":
    import sys
    dry = "--dry" in sys.argv
    results = repair_all(dry_run=dry)
    fixed = sum(1 for r in results if r.original_ok is False and r.repaired_ok and not r.flags)
    flagged = sum(1 for r in results if r.flags)
    already = sum(1 for r in results if r.original_ok)
    print(f"=== Spec repair {'(dry-run)' if dry else ''} ===")
    for r in results:
        if r.original_ok:
            print(f"  OK       {r.task_id}")
        elif r.repaired_ok and not r.flags:
            print(f"  FIXED    {r.task_id}  actions={r.actions}")
        else:
            print(f"  FLAGGED  {r.task_id}  flags={r.flags[:2]}")
    print(f"\nSamenvatting: {already} al-ok, {fixed} gerepareerd, {flagged} geflagd")
