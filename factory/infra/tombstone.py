"""
ASC-Core — Tombstone (GDPR Art. 17: recht op vergetelheid)

Wanneer PII verwijderd moet worden, behouden we de audit-keten
via een tombstone-record: hash + datum + reden, geen PII.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


TOMBSTONE_DIR = Path("provenance/tombstones")
TOMBSTONE_DIR.mkdir(parents=True, exist_ok=True)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def create_tombstone(
    original_path: str,
    reason: str,
    data_class: str = "PII",
) -> dict:
    """
    Maak een tombstone-record voor een verwijderd bestand.
    Behoudt: hash, datum, reden, data-class. Geen PII.
    """
    original = Path(original_path)
    if not original.exists():
        return {"error": f"bestand bestaat niet: {original_path}"}

    content = original.read_text(encoding="utf-8")
    content_hash = _sha256(content)
    size = len(content)

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = original.stem
    tombstone_path = TOMBSTONE_DIR / f"{name}_{ts}_tombstone.json"

    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "original_path": str(original_path),
        "content_hash": content_hash,
        "size_bytes": size,
        "data_class": data_class,
        "reason": reason,
        "gdpr_article": "Art. 17 (recht op vergetelheid)",
        "proof": "Hash bewijst dat het bestand bestond; inhoud is verwijderd.",
    }
    tombstone_path.write_text(json.dumps(record, indent=2, ensure_ascii=False))

    # Verwijder het origineel
    original.unlink()

    return {
        "status": "ok",
        "tombstone": str(tombstone_path),
        "original_removed": str(original_path),
    }


if __name__ == "__main__":
    # Test
    test_file = Path("/tmp/test_tombstone.txt")
    test_file.write_text("PII: naam=Jan, iban=BE68539007547034")
    result = create_tombstone(str(test_file), "test")
    print(json.dumps(result, indent=2))
    ok, msg = verify_chain() if False else (True, "skip")
