"""
ASC-Core — Assertion Generator (geen AI)
Genereert assertions uit bestaande code. Gegarandeerd correct.
"""
from __future__ import annotations

import inspect
import json
import random
from pathlib import Path

from factory.sandbox_executor import run_in_sandbox


def generate_assertions(code: str, fn_name: str, n: int = 5, max_probes: int = 200) -> list[str]:
    ns: dict = {"__name__": "__gen__"}
    try:
        exec(code, ns)
    except Exception:
        return []
    if fn_name not in ns or not callable(ns[fn_name]):
        return []
    fn = ns[fn_name]
    try:
        sig = inspect.signature(fn)
    except Exception:
        return []
    params = [p for p in sig.parameters.values() if p.default is inspect.Parameter.empty]
    if not params:
        params = list(sig.parameters.values())

    # Type-aware kandidaten (Regel: geen onzinnige inputs)
    TYPE_CANDIDATES = {
        "float": [0.0, 1.0, 10.0, 100.0, 1000.0, 0.5, 21.0],
        "int": [0, 1, 10, 100, 1000],
        "bool": [True, False],
        "str": ["", "540123456789012345", "BE68539007547034"],
        "List[float]": [[], [1.0], [1.0, 2.0, 3.0], [0.0] * 24, [1.0] * 24],
        "List[int]": [[], [1], [1, 2, 3]],
        "list": [[], [1], [1.0, 2.0]],
        "dict": [{}, {"a": 1.0}],
        "Dict[str, float]": [{}, {"a": 1.0}],
    }

    def _candidates_for_annotation(annotation) -> list:
        """Geef passende kandidaten voor een type-annotatie."""
        if annotation is inspect.Parameter.empty:
            return [0, 1, 10, 100, 0.0, 1.0, 10.0, 100.0]
        s = str(annotation)
        if s in TYPE_CANDIDATES:
            return TYPE_CANDIDATES[s]
        # Fallback: alles
        return [0.0, 1.0, 10.0, 100.0]

    params_with_types = [(p, _candidates_for_annotation(p.annotation)) for p in params]

    assertions: list[str] = []
    seen: set[str] = set()

    for _ in range(max_probes):
        if len(assertions) >= n:
            break
        args = [random.choice(cands) for _, cands in params_with_types]
        try:
            result = fn(*args)
        except Exception:
            continue
        args_repr = ", ".join(repr(a) for a in args)
        assertion = f"assert {fn_name}({args_repr}) == {repr(result)}"
        if assertion in seen:
            continue
        seen.add(assertion)
        r = run_in_sandbox(code, [assertion], timeout_seconds=2.0)
        if r.passed:
            assertions.append(assertion)
    return assertions


def generate_for_spec(spec_path: str, n: int = 5) -> dict:
    spec = json.loads(Path(spec_path).read_text())
    fn = spec.get("function_name")
    code_path = Path(f"src/{fn}.py")
    if not code_path.exists():
        return {"status": "no_code", "fn": fn}
    code = code_path.read_text()
    assertions = generate_assertions(code, fn, n=n)
    if len(assertions) < 4:
        return {"status": "te_weinig", "fn": fn, "n": len(assertions), "assertions": assertions}
    return {"status": "ok", "fn": fn, "assertions": assertions, "n": len(assertions)}


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Gebruik: python3 -m factory.network.assertion_generator <spec_path>")
        sys.exit(2)
    print(json.dumps(generate_for_spec(sys.argv[1]), indent=2, ensure_ascii=False))
