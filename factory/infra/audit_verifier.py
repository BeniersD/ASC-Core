"""ASC-Core — Audit Verifier (P5)."""
from __future__ import annotations
import glob, hashlib, json
from dataclasses import dataclass
from pathlib import Path

def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

@dataclass
class VerifyResult:
    total: int
    valid: int
    invalid: int
    errors: list[str]

def verify_audit(path: str) -> tuple[bool, str]:
    try:
        data = json.loads(Path(path).read_text())
    except Exception as e:
        return False, f"onleesbaar: {e}"
    loop = data.get("loop", {})
    if not loop:
        return True, "geen loop (skip)"
    spec_hash = loop.get("spec_hash", "")
    if spec_hash and len(spec_hash) != 64:
        return False, f"spec_hash lengte {len(spec_hash)} != 64"
    code_hash = loop.get("final_code_hash", "")
    if code_hash and len(code_hash) != 64:
        return False, f"final_code_hash lengte {len(code_hash)} != 64"
    for it in loop.get("iterations", []):
        if "code_hash" in it and it["code_hash"] and len(it["code_hash"]) != 64:
            return False, f"iter {it.get('iteration')}: code_hash ongeldig"
    return True, "ok"

def verify_all(audit_dir: str = "provenance/archive") -> VerifyResult:
    paths = sorted(glob.glob(f"{audit_dir}/*.json"))
    valid = invalid = 0
    errors: list[str] = []
    for path in paths:
        ok, msg = verify_audit(path)
        if ok:
            valid += 1
        else:
            invalid += 1
            errors.append(f"{Path(path).name}: {msg}")
    return VerifyResult(total=len(paths), valid=valid, invalid=invalid, errors=errors)

if __name__ == "__main__":
    result = verify_all()
    print(f"=== Audit-verificatie ===")
    print(f"  Totaal:  {result.total}")
    print(f"  Geldig:  {result.valid}")
    print(f"  Ongeldig: {result.invalid}")
    for e in result.errors[:5]:
        print(f"    {e}")
    import sys
    sys.exit(0 if result.invalid == 0 else 1)
