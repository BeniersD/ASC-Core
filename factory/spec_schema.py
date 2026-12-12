"""
ASC-Core — G0: Specification Schema Validator
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

TIERS = ("S0", "S1", "S2", "S3")
TASK_ID_PATTERN = re.compile(r"^(issue|task)_\d+$")
VERSION_PATTERN = re.compile(r"^\d+\.\d+$")
IDENTIFIER_PATTERN = re.compile(r"^[a-z_][a-z0-9_]*$")

MIN_ASSERTIONS = 4
MIN_ASSERTION_LENGTH = 6
MIN_GOAL_LENGTH = 20


class SpecValidationError(ValueError):
    def __init__(self, field: str, reason: str) -> None:
        self.field = field
        self.reason = reason
        super().__init__(f"G0 [{field}]: {reason}")


@dataclass(frozen=True)
class Z3Check:
    description: str
    z3_python_script: str


@dataclass(frozen=True)
class Spec:
    task_id: str
    version: str
    criticality_tier: str
    function_name: str
    goal: str
    constraints: tuple[str, ...]
    verification_assertions: tuple[str, ...]
    z3_formal_check: Z3Check | None
    implementation_hint: str = ""
    spec_history_hashes: tuple[str, ...] = field(default_factory=tuple)
    evolution_log: tuple[str, ...] = field(default_factory=tuple)


def _require_string(obj: dict, key: str, *, min_len: int = 1) -> str:
    if key not in obj:
        raise SpecValidationError(key, "verplicht veld ontbreekt")
    val = obj[key]
    if not isinstance(val, str):
        raise SpecValidationError(key, f"verwacht str, kreeg {type(val).__name__}")
    if len(val.strip()) < min_len:
        raise SpecValidationError(key, f"te kort (min {min_len} tekens)")
    return val.strip()


def _require_string_list(obj: dict, key: str, *, min_items: int = 0) -> tuple[str, ...]:
    if key not in obj:
        raise SpecValidationError(key, "verplicht veld ontbreekt")
    val = obj[key]
    if not isinstance(val, list):
        raise SpecValidationError(key, f"verwacht list, kreeg {type(val).__name__}")
    if len(val) < min_items:
        raise SpecValidationError(key, f"min {min_items} items nodig, kreeg {len(val)}")
    out = []
    for i, item in enumerate(val):
        if not isinstance(item, str):
            raise SpecValidationError(f"{key}[{i}]", f"verwacht str, kreeg {type(item).__name__}")
        out.append(item)
    return tuple(out)


def validate_spec(raw: dict[str, Any]) -> Spec:
    if not isinstance(raw, dict):
        raise SpecValidationError("$root", f"verwacht dict, kreeg {type(raw).__name__}")

    task_id = _require_string(raw, "task_id")
    if not TASK_ID_PATTERN.match(task_id):
        raise SpecValidationError("task_id", f"'{task_id}' matcht niet ^(issue|task)_\\d+$")

    version = _require_string(raw, "version")
    if not VERSION_PATTERN.match(version):
        raise SpecValidationError("version", f"'{version}' matcht niet ^\\d+\\.\\d+$")

    tier = _require_string(raw, "criticality_tier")
    if tier not in TIERS:
        raise SpecValidationError("criticality_tier", f"'{tier}' niet in {TIERS}")

    fn = _require_string(raw, "function_name")
    if not IDENTIFIER_PATTERN.match(fn):
        raise SpecValidationError("function_name", f"'{fn}' is geen geldige snake_case identifier")

    goal = _require_string(raw, "goal", min_len=MIN_GOAL_LENGTH)
    constraints = _require_string_list(raw, "constraints", min_items=1)
    assertions = _require_string_list(raw, "verification_assertions", min_items=MIN_ASSERTIONS)
    for i, a in enumerate(assertions):
        if len(a) < MIN_ASSERTION_LENGTH:
            raise SpecValidationError(f"verification_assertions[{i}]", f"te kort: '{a}'")
        if not a.lstrip().startswith("assert "):
            raise SpecValidationError(f"verification_assertions[{i}]", f"moet beginnen met 'assert ': '{a[:40]}'")
        if a.strip() in ("assert True", "assert False", "assert 1", "assert 0"):
            raise SpecValidationError(f"verification_assertions[{i}]", f"placeholder-assertion '{a.strip()}' niet toegestaan")

    z3_raw = raw.get("z3_formal_check")
    z3_check: Z3Check | None = None
    if z3_raw is not None:
        if not isinstance(z3_raw, dict):
            raise SpecValidationError("z3_formal_check", "verwacht dict")
        z3_check = Z3Check(
            description=_require_string(z3_raw, "description"),
            z3_python_script=_require_string(z3_raw, "z3_python_script", min_len=10),
        )

    if tier in ("S0", "S1") and z3_check is None:
        raise SpecValidationError("z3_formal_check", f"tier {tier} vereist een z3_formal_check")

    return Spec(
        task_id=task_id,
        version=version,
        criticality_tier=tier,
        function_name=fn,
        goal=goal,
        constraints=constraints,
        verification_assertions=assertions,
        z3_formal_check=z3_check,
        implementation_hint=str(raw.get("implementation_hint", "")),
        spec_history_hashes=tuple(raw.get("spec_history_hashes", [])),
        evolution_log=tuple(raw.get("evolution_log", [])),
    )


def validate_file(path: str) -> Spec:
    with open(path, "r", encoding="utf-8") as f:
        try:
            raw = json.load(f)
        except json.JSONDecodeError as e:
            raise SpecValidationError("$root", f"ongeldige JSON: {e}") from e
    return validate_spec(raw)


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Gebruik: python -m factory.spec_schema <pad>")
        sys.exit(2)
    try:
        spec = validate_file(sys.argv[1])
        print(f"PASS G0: {spec.task_id} ({spec.criticality_tier}) — {spec.function_name}")
    except SpecValidationError as e:
        print(f"FAIL G0: {e}")
        sys.exit(1)
