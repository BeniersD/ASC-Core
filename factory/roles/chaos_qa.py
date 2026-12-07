"""
ASC-Core — Chaos QA Role (Regel 1, 9)

Vierde rol van de review loop. Voert mutation testing uit (G9):
injecteert AST-mutaties in de code en kijkt of de assertions ze doden.

Score = (gedode mutanten / totaal geprobeerde mutanten) × 100.
Faalt als score < policy.min_mutation_score_pct van de tier.
"""
from __future__ import annotations

import ast
import copy

from factory.quality_policy import get_policy
from factory.roles.base import Feedback, Role, RoleResult, RoleStatus


class _MutantGenerator(ast.NodeTransformer):
    """Injecteert één mutatie per aanroep (op index target_index)."""

    def __init__(self, target_index: int):
        self.target_index = target_index
        self.current_index = 0
        self.mutated = False

    def visit_Compare(self, node):
        self.generic_visit(node)
        if not self.mutated and node.ops and self.current_index == self.target_index:
            op = node.ops[0]
            replacements = {
                ast.Gt: ast.GtE, ast.GtE: ast.Gt,
                ast.Lt: ast.LtE, ast.LtE: ast.Lt,
                ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
            }
            for src, dst in replacements.items():
                if isinstance(op, src):
                    node.ops[0] = dst()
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
            for src, dst in replacements.items():
                if isinstance(node.op, src):
                    node.op = dst()
                    self.mutated = True
                    break
        self.current_index += 1
        return node


def _test_mutant(code: str, assertions: list[str]) -> bool:
    """True = mutant gedood (test faalt), False = mutant overleefde."""
    ns: dict = {"__name__": "__chaos_qa__"}
    try:
        exec(code, ns)
        for a in assertions:
            exec(a, ns)
        return False
    except Exception:
        return True


def run_mutation_analysis(code: str, assertions: list[str], max_mutants: int = 15) -> tuple[float, int, int]:
    """Retourneert (score_pct, killed, total)."""
    try:
        original_tree = ast.parse(code)
    except SyntaxError:
        return (0.0, 0, 0)

    killed = 0
    total = 0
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

    score = round((killed / total) * 100.0, 1) if total > 0 else 100.0
    return (score, killed, total)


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

        score, killed, total = run_mutation_analysis(code, assertions)

        try:
            policy = get_policy(tier)
            threshold = policy.min_mutation_score_pct
        except ValueError:
            threshold = 70.0

        output = {
            "mutation_score_pct": score,
            "mutants_killed": killed,
            "mutants_total": total,
            "threshold": threshold,
        }

        if score < threshold:
            return RoleResult(
                status=RoleStatus.FAILED, output=output,
                feedback=[Feedback(
                    gate_id="G9",
                    reason=f"mutation score {score}% < {threshold}% (tier {tier})",
                    detail=f"{killed}/{total} mutanten gedood",
                    suggestion="Voeg assertions toe voor randgevallen: gelijkheid, negatieve waarden, nul, type-verwisselingen.",
                )],
            )

        return RoleResult(status=RoleStatus.OK, output=output)
