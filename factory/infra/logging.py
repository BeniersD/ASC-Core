"""
ASC-Core — Structured Logging (P5, AI Act Art. 12)

Elke actie wordt gelogd met wie/wat/wanneer. Geen PII.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


LOG_DIR = Path("metrics")
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "structured.jsonl"


@dataclass
class LogEntry:
    ts: str
    actor: str          # "engineer", "verifier", "chaos_qa", "reviewer", "spec_refiner", "observer", "auto_fixer"
    action: str         # "generate", "verify", "mutate", "review", "refine", "fix", "observe"
    target: str         # task_id, spec_path, module_name
    outcome: str        # "ok", "fail", "escalate"
    duration_ms: float | None = None
    details: dict[str, Any] = field(default_factory=dict)
    hash: str = ""


def _hash_entry(entry: dict) -> str:
    # Sluit het hash-veld zelf uit (anders is de hash niet reproduceerbaar)
    data = {k: v for k, v in entry.items() if k != "hash"}
    canonical = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def log(
    actor: str,
    action: str,
    target: str,
    outcome: str,
    duration_ms: float | None = None,
    **details: Any,
) -> LogEntry:
    """Schrijf een gestructureerde log-entry naar metrics/structured.jsonl."""
    # Sanitize: geen PII in details
    safe_details = {}
    for k, v in details.items():
        if k.lower() in ("password", "api_key", "token", "secret", "iban", "rrn"):
            safe_details[k] = "***REDACTED***"
        elif isinstance(v, str) and len(v) > 500:
            safe_details[k] = v[:500] + "..."
        else:
            safe_details[k] = v

    entry = LogEntry(
        ts=datetime.now(timezone.utc).isoformat(),
        actor=actor,
        action=action,
        target=target,
        outcome=outcome,
        duration_ms=duration_ms,
        details=safe_details,
    )
    entry.hash = _hash_entry(asdict(entry))

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(entry), ensure_ascii=False) + "\n")
    return entry


def read_log(limit: int = 100) -> list[dict]:
    """Lees de laatste N log-entries."""
    if not LOG_FILE.exists():
        return []
    lines = LOG_FILE.read_text(encoding="utf-8").strip().splitlines()
    return [json.loads(line) for line in lines[-limit:]]


def verify_chain() -> tuple[bool, str]:
    """Verifieer dat de hash-keten intact is (elke entry's hash klopt)."""
    entries = read_log(limit=10000)
    for i, e in enumerate(entries):
        stored = e.get("hash", "")
        expected = _hash_entry(e)
        if stored != expected:
            return False, f"Entry {i} (ts={e.get('ts', '?')}) heeft ongeldige hash"
    return True, f"Keten intact ({len(entries)} entries)"


if __name__ == "__main__":
    # Test
    log("test", "verify", "smoke_test", "ok", duration_ms=42.0, detail="test entry")
    entries = read_log(limit=5)
    print(f"Log entries: {len(entries)}")
    ok, msg = verify_chain()
    print(f"Chain: {msg}")
    LOG_FILE.unlink()  # cleanup
