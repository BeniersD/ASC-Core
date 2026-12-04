import os
import ast
import glob
import json
import copy
from datetime import datetime, timezone

class MutantGenerator(ast.NodeTransformer):
    """Injecteert gecontroleerde mutaties in de AST om de sterkte van tests te meten."""
    def __init__(self, target_index: int):
        self.target_index = target_index
        self.current_index = 0
        self.mutated = False

    def visit_Compare(self, node):
        self.generic_visit(node)
        if not self.mutated and node.ops:
            if self.current_index == self.target_index:
                op = node.ops[0]
                if isinstance(op, ast.Gt):
                    node.ops[0] = ast.GtE()
                elif isinstance(op, ast.GtE):
                    node.ops[0] = ast.Gt()
                elif isinstance(op, ast.Lt):
                    node.ops[0] = ast.LtE()
                elif isinstance(op, ast.LtE):
                    node.ops[0] = ast.Lt()
                elif isinstance(op, ast.Eq):
                    node.ops[0] = ast.NotEq()
                self.mutated = True
            self.current_index += 1
        return node

    def visit_BinOp(self, node):
        self.generic_visit(node)
        if not self.mutated:
            if self.current_index == self.target_index:
                if isinstance(node.op, ast.Add):
                    node.op = ast.Sub()
                    self.mutated = True
                elif isinstance(node.op, ast.Sub):
                    node.op = ast.Add()
                    self.mutated = True
                elif isinstance(node.op, ast.Mult):
                    node.op = ast.Div()
                    self.mutated = True
            self.current_index += 1
        return node

def test_mutant(gemuteerde_code: str, assertions: list[str]) -> bool:
    """Retourneert True als de mutant gedood is (test faalt), False als de mutant overleefde."""
    ns = {"__name__": "__chaos_qa__"}
    try:
        exec(gemuteerde_code, ns)
        for regel in assertions:
            exec(regel, ns)
        return False  # Mutant overleefde alle tests!
    except Exception:
        return True   # Mutant gevangen en gedood!

def run_mutation_testing():
    print("=== ASC-Core Autonomous Chaos & Mutation QA ===")
    os.makedirs("provenance", exist_ok=True)

    for spec_pad in sorted(glob.glob("specs/*.json")):
        with open(spec_pad, "r", encoding="utf-8") as f:
            spec = json.load(f)
        tid = spec.get("task_id")
        fn = spec.get("function_name", tid)
        src_pad = f"src/{fn}.py"
        audit_pad = f"provenance/{tid}_audit.json"

        if not (os.path.exists(src_pad) and os.path.exists(audit_pad)):
            continue

        with open(src_pad, "r", encoding="utf-8") as cf:
            code = cf.read()
        with open(audit_pad, "r", encoding="utf-8") as af:
            audit = json.load(af)

        if audit.get("release_decision") != "ADMITTED":
            continue

        if "mutation_score_pct" in audit.get("quality_gate", {}):
            continue

        assertions = spec.get("verification_assertions", [])
        if not assertions:
            continue

        try:
            originele_boom = ast.parse(code)
        except Exception:
            continue

        totaal_mutanten = 0
        gedood = 0

        for idx in range(15):
            boom_kopie = copy.deepcopy(originele_boom)
            gen = MutantGenerator(idx)
            nieuwe_boom = gen.visit(boom_kopie)
            if not gen.mutated:
                break
            ast.fix_missing_locations(nieuwe_boom)
            try:
                gemuteerde_code = ast.unparse(nieuwe_boom)
            except Exception:
                continue
            totaal_mutanten += 1
            if test_mutant(gemuteerde_code, assertions):
                gedood += 1

        score = round((gedood / totaal_mutanten) * 100.0, 1) if totaal_mutanten > 0 else 100.0
        q_gate = audit.setdefault("quality_gate", {})
        q_gate["mutation_score_pct"] = score
        q_gate["mutants_killed"] = f"{gedood}/{totaal_mutanten}"
        q_gate["chaos_qa_timestamp"] = datetime.now(timezone.utc).isoformat()

        with open(audit_pad, "w", encoding="utf-8") as af:
            json.dump(audit, af, indent=2)

        print(f"[Chaos QA] {fn}(): Mutation Score {score}% ({gedood}/{totaal_mutanten} mutanten gedood)")

if __name__ == "__main__":
    run_mutation_testing()
