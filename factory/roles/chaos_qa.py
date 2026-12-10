"""
ASC-Core — Chaos QA Role (Regel 1, 9)
"""
from __future__ import annotations

import ast
import copy

from factory.quality_policy import get_policy
from factory.roles.base import Feedback, Role, RoleResult, RoleStatus


class _MutantGenerator(ast.NodeTransformer):
    def __init__(self, target_index: int):
        self.target_index = target_index
        self.current_index = 0
        self.mutated = False
        self.mutation_info = ""

    def visit_Compare(self, node):
        self.generic_visit(node)
        if not self.mutated and node.ops and self.current_index == self.target_index:
            op = node.ops[0]
            replacements = {
                ast.Gt: ast.GtE, ast.GtE: ast.Gt,
                ast.Lt: ast.LtE, ast.LtE: ast.Lt,
                ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
            }
            for src_op, dst_op in replacements.items():
                if isinstance(op, src_op):
                    old_name = type(op).__name__
                    new_name = dst_op.__name__
                    try:
                        expr = ast.unparse(node)[:80]
                    except Exception:
                        expr = "?"
                    self.mutation_info = f"Vergelijking {old_name}->{new_name} in: {expr}"
                    node.ops[0] = dst_op()
                    self.mutated = True
                    break
        if node.ops:
            self.current_index += 1
        return node

    def visit_BinOp(self, node):
        self.generic_visit(node)
        if not self.mutated and self.current_index == self.target_index:
            replacements = {
                ast.Add: ast.Sub, ast.Sub: ast.Add,
                ast.Mult: ast.Div, ast.Div: ast.Mult,
            }
            for src_op, dst_op in replacements.items():
                if isinstance(node.op, src_op):
                    old_name = type(node.op).__name__
                    new_name = dst_op.__name__
                    try:
                        expr = ast.unparse(node)[:80]
                    except Exception:
                        expr = "?"
                    self.mutation_info = f"Bewerking {old_name}->{new_name} in: {expr}"
                    node.op = dst_op()
                    self.mutated = True
                    break
        self.current_index += 1
        return node


def _test_mutant(code: str, assertions: list[str]) -> bool:
    ns: dict = {"__name__": "__chaos_qa__"}
    try:
        exec(code, ns)
        for a in assertions:
            exec(a, ns)
        return False
    except Exception:
        return True


def _is_equivalent_mutant(original_code: str, mutant_code: str, n_samples: int = 20) -> bool:
    """Test of een mutant semantisch equivalent is aan het origineel.
    Bemonstert random inputs en vergelijkt uitkomsten.
    Als alle n_samples hetzelfde antwoorden: equivalent.
    """
    import inspect
    import random

    orig_ns: dict = {"__name__": "__eq_orig__"}
    mut_ns: dict = {"__name__": "__eq_mut__"}
    try:
        exec(original_code, orig_ns)
        exec(mutant_code, mut_ns)
    except Exception:
        return False

    # Vind de eerste functie in de originele code
    orig_funcs = [n for n, o in orig_ns.items() if callable(o) and not n.startswith("_")]
    if not orig_funcs:
        return False
    fn_name = orig_funcs[0]
    if fn_name not in mut_ns:
        return False

    orig_fn = orig_ns[fn_name]
    mut_fn = mut_ns[fn_name]

    # Bepaal aantal parameters
    try:
        sig = inspect.signature(orig_fn)
        params = list(sig.parameters.values())
    except Exception:
        return False

    # Random input-generator
    candidates = [0, 1, -1, 0.0, 1.0, -1.0, 0.5, -0.5, 100, -100, 100.0, -100.0, 2.5, 21.0, 6.0, 0.01]
    random.seed(42)
    for _ in range(n_samples):
        args = []
        for p in params:
            if p.default is not inspect.Parameter.empty:
                continue
            args.append(random.choice(candidates))
        try:
            r_orig = orig_fn(*args)
            r_mut = mut_fn(*args)
            if r_orig != r_mut:
                return False
        except Exception:
            continue

    return True


def run_mutation_analysis(
    code: str, assertions: list[str], max_mutants: int = 15,
) -> tuple[float, int, int]:
    score, killed, total, _ = run_mutation_analysis_with_survivors(code, assertions, max_mutants)
    return (score, killed, total)


def run_mutation_analysis_with_survivors(
    code: str, assertions: list[str], max_mutants: int = 15,
) -> tuple[float, int, int, list[dict]]:
    try:
        original_tree = ast.parse(code)
    except SyntaxError:
        return (0.0, 0, 0, [])

    killed = 0
    total = 0
    survivors: list[dict] = []

    for idx in range(max_mutants):
        tree_copy = copy.deepcopy(original_tree)
        gen = _MutantGenerator(idx)
        new_tree = gen.visit(tree_copy)
        if not gen.mutated:
            break
        ast.fix_missing_locations(new_tree)
        try:
            mutant_code = ast.unparse(new_tree)
        except Exception:
            continue
        total += 1
        if _test_mutant(mutant_code, assertions):
            killed += 1
        else:
            # Check of het een equivalente mutant is: zelfde gedrag als origineel
            if _is_equivalent_mutant(code, mutant_code):
                # Equivalente mutant: telt als gedood (er is niets te doden)
                killed += 1
            else:
                survivors.append({
                    "idx": idx,
                    "mutant_code": mutant_code,
                    "diff_hint": gen.mutation_info or "onbekend",
                })

    score = round((killed / total) * 100.0, 1) if total > 0 else 100.0
    return (score, killed, total, survivors)


class ChaosQARole(Role):
    name = "chaos_qa"
    tier = 3
    description = "Mutation testing (G9) tegen policy-drempel per tier"

    def can_handle(self, task: dict) -> bool:
        spec = task.get("spec")
        code = task.get("code")
        return isinstance(spec, dict) and isinstance(code, str) and bool(code.strip())

    def execute(self, task: dict) -> RoleResult:
        spec = task["spec"]
        code = task["code"]
        tier = spec.get("criticality_tier", "S2")
        assertions = spec.get("verification_assertions", [])

        if not assertions:
            return RoleResult(
                status=RoleStatus.FAILED,
                output={"mutation_score_pct": 0.0, "mutants_killed": 0, "mutants_total": 0},
                feedback=[Feedback(
                    gate_id="G9", reason="geen assertions",
                    detail="mutation testing vereist assertions om mutanten te doden",
                    suggestion="Voeg minimaal 4 assertions toe.",
                )],
            )

        score, killed, total, survivors = run_mutation_analysis_with_survivors(code, assertions)

        try:
            threshold = get_policy(tier).min_mutation_score_pct
        except ValueError:
            threshold = 70.0

        output = {
            "mutation_score_pct": score,
            "mutants_killed": killed,
            "mutants_total": total,
            "threshold": threshold,
            "survivors": survivors,
        }

        if score < threshold:
            hints = "; ".join(s["diff_hint"] for s in survivors[:3]) or "onbekend"
            return RoleResult(
                status=RoleStatus.FAILED, output=output,
                feedback=[Feedback(
                    gate_id="G9",
                    reason=f"mutation score {score}% < {threshold}% (tier {tier})",
                    detail=f"{killed}/{total} gedood. Overlevenden: {hints}",
                    suggestion="Voeg assertions toe die specifiek deze mutanten doden.",
                )],
            )

        return RoleResult(status=RoleStatus.OK, output=output)
