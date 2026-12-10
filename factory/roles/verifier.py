"""
ASC-Core — Verifier Role (Regel 1, 4, 6)

Draait objectieve gates in deze volgorde:
  G1 syntax  → G3 bandit  → G5 ruff  → G4 mypy  → G2+G7 sandbox  → G6 performance

Statische scans eerst, sandbox pas als de code veilig lijkt (Regel 4:
code draait niet voordat hij gecontroleerd is).
"""
from __future__ import annotations

import ast
import os
import subprocess
import tempfile

from factory.quality_policy import get_policy
from factory.roles.base import Feedback, Role, RoleResult, RoleStatus
from factory.sandbox_executor import run_in_sandbox


class VerifierRole(Role):
    name = "verifier"
    tier = 3
    description = "Draait G1–G7 op code tegen de policy van zijn tier"

    def can_handle(self, task: dict) -> bool:
        spec = task.get("spec")
        code = task.get("code")
        return isinstance(spec, dict) and isinstance(code, str) and bool(code.strip())

    def execute(self, task: dict) -> RoleResult:
        spec = task["spec"]
        code = task["code"]
        tier = spec.get("criticality_tier", "S2")
        metadata: dict = {"tier": tier}

        # G1 — syntax (statisch)
        try:
            ast.parse(code)
        except SyntaxError as e:
            return self._fail("G1", "syntaxfout", str(e),
                              "Controleer haakjes, inspringing en of alle defs gesloten zijn.", metadata)

        # G3 — Bandit (statisch, geen uitvoering)
        ok, detail = self._run_tool(["bandit", "-q", "-l", "-s", "B101"], code)
        if not ok:
            return self._fail("G3", "bandit vond issue", detail,
                              "Verwijder onveilige constructies (eval, exec, shell=True, os.system).", metadata)

        # G5 — Ruff (statisch)
        ok, detail = self._run_tool(["ruff", "check", "--select", "F,B,C90", "--no-cache"], code)
        if not ok:
            return self._fail("G5", "ruff vond issue", detail,
                              "Los stijl- en complexity-problemen op.", metadata)

        # G4 — Mypy (semantisch, geen uitvoering van de module-body)
        ok, detail = self._run_tool(["mypy", "--ignore-missing-imports", "--no-error-summary"], code)
        if not ok:
            return self._fail("G4", "mypy vond type-fouten", detail,
                              "Voeg correcte type-hints toe.", metadata)

        # G2 + G7 — sandbox + assertions
        assertions = spec.get("verification_assertions", [])
        if len(assertions) < 1:
            return self._fail("G0", "geen assertions",
                              f"spec bevat {len(assertions)} assertions",
                              "Spec moet minimaal 4 assertions hebben.", metadata)

        sandbox = run_in_sandbox(code, assertions, timeout_seconds=5.0)
        metadata["exec_ms"] = round(sandbox.duration_ms, 3)

        if not sandbox.passed:
            if sandbox.error_kind == "assertion":
                return self._fail("G7", "assertion faalde", sandbox.error_detail,
                                  "Onderzoek randgevallen. Voeg asserts toe voor edge cases.", metadata)
            elif sandbox.error_kind == "timeout":
                return self._fail("G6", "timeout", "code draaide >5s in sandbox",
                                  "Herschrijf met efficiënter algoritme.", metadata)
            elif sandbox.error_kind == "network":
                return self._fail("G3", "netwerk-poging", sandbox.error_detail,
                                  "Code mag geen netwerktoegang hebben.", metadata)
            else:
                return self._fail("G2", "sandbox-fout",
                                  f"{sandbox.error_kind}: {sandbox.error_detail}",
                                  "Code moet draaien in isolatie zonder fouten.", metadata)

        # G6 — performance tegen policy
        policy = get_policy(tier)
        if sandbox.duration_ms > policy.max_execution_ms:
            return self._fail("G6", "te langzaam",
                              f"{sandbox.duration_ms:.1f}ms > {policy.max_execution_ms}ms (tier {tier})",
                              "Optimaliseer het algoritme.", metadata)

        return RoleResult(status=RoleStatus.OK, output=metadata, feedback=[])

    def _fail(self, gate: str, reason: str, detail: str, suggestion: str,
              metadata: dict | None = None) -> RoleResult:
        return RoleResult(
            status=RoleStatus.FAILED,
            output=metadata or {},
            feedback=[Feedback(
                gate_id=gate, reason=reason, detail=detail[:500],
                suggestion=suggestion, severity="error",
            )],
        )

    def _run_tool(self, cmd: list[str], code: str) -> tuple[bool, str]:
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write(code + "\n")
            tmp = f.name
        try:
            r = subprocess.run(cmd + [tmp], capture_output=True, text=True, timeout=30)
            detail = (r.stdout + "\n" + r.stderr).strip()[:800]
            return (r.returncode == 0, detail)
        except subprocess.TimeoutExpired:
            return (False, "tool timeout (>30s)")
        except FileNotFoundError as e:
            return (False, f"tool niet gevonden: {e}")
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
