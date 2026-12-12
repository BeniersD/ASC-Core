"""
ASC-Core — Sandbox Executor (Regel 4)

Voert LLM-gegenereerde code uit in een geïsoleerd subprocess met:
- CPU- en geheugenlimieten (via resource.setrlimit op POSIX)
- Geen netwerktoegang (socket.socket geblokkeerd)
- Geen API-keys in env (env wordt gestript)
- Aparte working directory
- Harde timeout

Regel 4 van de grondwet: geen in-process exec.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import textwrap
import time
from dataclasses import dataclass
from typing import Literal


import re as _re


def _strip_future_imports(code: str) -> str:
    """Strip 'from __future__ import ...' — moet eerste regel zijn, maar sandbox plakt bootstrap ervoor."""
    return _re.sub(r"^from __future__ import .*$\n?", "", code, flags=_re.MULTILINE)


ErrorKind = Literal[
    "ok", "timeout", "memory", "syntax",
    "assertion", "runtime", "network", "import",
]


@dataclass(frozen=True)
class SandboxResult:
    passed: bool
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: float
    error_kind: ErrorKind
    error_detail: str = ""


_SANDBOX_BOOTSTRAP = textwrap.dedent('''
    import sys

    # Netwerk volledig blokkeren vóór de te testen code draait.
    import socket

    class _NetworkBlocked(RuntimeError):
        pass

    class _BlockedSocket:
        def __init__(self, *args, **kwargs):
            raise _NetworkBlocked("Netwerk geblokkeerd in sandbox")
        def __getattr__(self, name):
            raise _NetworkBlocked("Netwerk geblokkeerd in sandbox")

    socket.socket = _BlockedSocket  # type: ignore
    socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(_NetworkBlocked("Netwerk geblokkeerd in sandbox"))  # type: ignore
    socket.gethostbyname = lambda *a, **k: (_ for _ in ()).throw(_NetworkBlocked("Netwerk geblokkeerd in sandbox"))  # type: ignore
''').strip()


def _make_runner_script(code: str, assertions: list[str]) -> str:
    """Runner draait elke assertion apart zodat we weten WELKE faalde."""
    code = _strip_future_imports(code)
    lines = [
        "import sys, traceback",
        "",
        "# --- BOOTSTRAP ---",
        _SANDBOX_BOOTSTRAP,
        "",
        "# --- TEST-CODE ---",
        code,
        "",
        "# --- ASSERTIONS (één per keer) ---",
        "for _a in " + repr(assertions) + ":",
        "    try:",
        "        exec(_a, globals())",
        "    except AssertionError as e:",
        "        _msg = str(e) or 'geen detail'",
        "        print('__SANDBOX_FAILED__:assertion:' + _a + ' -> ' + _msg)",
        "        sys.exit(1)",
        "    except Exception as e:",
        "        print('__SANDBOX_FAILED__:runtime:' + _a + ' -> ' + type(e).__name__ + ': ' + str(e))",
        "        traceback.print_exc()",
        "        sys.exit(1)",
        "",
        "print('__SANDBOX_PASSED__')",
    ]
    return "\n".join(lines)


def _limit_resources(memory_mb: int, cpu_seconds: int):
    """preexec_fn die in het kindproces draait (alleen POSIX)."""
    def _apply():
        try:
            import resource
            mem_bytes = memory_mb * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
        except Exception:
            pass
    return _apply


def run_in_sandbox(
    code: str,
    assertions: list[str],
    *,
    timeout_seconds: float = 5.0,
    memory_mb: int = 256,
) -> SandboxResult:
    """Voert code + assertions uit in een geïsoleerd subprocess."""
    if not isinstance(code, str) or not code.strip():
        return SandboxResult(
            passed=False, exit_code=-1, stdout="", stderr="",
            duration_ms=0.0, error_kind="syntax", error_detail="lege code",
        )

    with tempfile.TemporaryDirectory(prefix="asc_sandbox_") as tmpdir:
        runner_path = os.path.join(tmpdir, "runner.py")
        with open(runner_path, "w", encoding="utf-8") as f:
            f.write(_make_runner_script(code, assertions))

        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "PYTHONPATH": os.getcwd(),
            "HOME": tmpdir,
            "TMPDIR": tmpdir,
            "PYTHONDONTWRITEBYTECODE": "1",
        }

        start = time.perf_counter()
        try:
            result = subprocess.run(
                [sys.executable, runner_path],
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                env=env,
                cwd=tmpdir,
                preexec_fn=_limit_resources(memory_mb, int(timeout_seconds) + 1)
                    if os.name == "posix" else None,
            )
            duration_ms = (time.perf_counter() - start) * 1000.0
            stdout, stderr, exit_code = result.stdout, result.stderr, result.returncode
        except subprocess.TimeoutExpired:
            duration_ms = (time.perf_counter() - start) * 1000.0
            return SandboxResult(
                passed=False, exit_code=-1, stdout="", stderr="",
                duration_ms=duration_ms, error_kind="timeout",
                error_detail=f"timeout na {timeout_seconds}s",
            )

    if "__SANDBOX_PASSED__" in stdout:
        return SandboxResult(
            passed=True, exit_code=0, stdout=stdout, stderr=stderr,
            duration_ms=duration_ms, error_kind="ok",
        )

    combined = stdout + "\n" + stderr
    if "Netwerk geblokkeerd" in combined or "_NetworkBlocked" in combined:
        kind: ErrorKind = "network"
        detail = "poging tot netwerktoegang geblokkeerd"
    elif "MemoryError" in combined or "Cannot allocate memory" in combined:
        kind, detail = "memory", "geheugenlimiet overschreden"
    elif "SyntaxError" in combined:
        kind, detail = "syntax", "syntaxfout"
    elif "__SANDBOX_FAILED__:assertion:" in combined:
        kind = "assertion"
        idx = combined.find("__SANDBOX_FAILED__:assertion:")
        detail = combined[idx:].split("\n")[0].split(":", 2)[-1]
    elif "ModuleNotFoundError" in combined or "ImportError" in combined:
        kind, detail = "import", "verboden of ontbrekende import"
    else:
        kind, detail = "runtime", "runtime error"

    return SandboxResult(
        passed=False, exit_code=exit_code, stdout=stdout, stderr=stderr,
        duration_ms=duration_ms, error_kind=kind, error_detail=detail,
    )


if __name__ == "__main__":
    print("=== Sandbox rooktest ===")

    good = run_in_sandbox(
        "def add(a, b):\n    return a + b",
        ["assert add(1, 2) == 3", "assert add(0, 0) == 0",
         "assert add(-1, 1) == 0", "assert add(10, 20) == 30"],
    )
    print(f"Goede code:      passed={good.passed} kind={good.error_kind} duur={good.duration_ms:.1f}ms")

    bad = run_in_sandbox(
        "def add(a, b):\n    return a - b",
        ["assert add(1, 2) == 3", "assert add(0, 0) == 0",
         "assert add(-1, 1) == 0", "assert add(10, 20) == 30"],
    )
    print(f"Slechte code:    passed={bad.passed} kind={bad.error_kind} detail={bad.error_detail!r}")

    network = run_in_sandbox(
        "import socket\ns = socket.socket()",
        ["assert True", "assert True", "assert True", "assert True"],
    )
    print(f"Netwerk-poging:  passed={network.passed} kind={network.error_kind}")

    timeout = run_in_sandbox(
        "while True: pass",
        ["assert True", "assert True", "assert True", "assert True"],
        timeout_seconds=1.0,
    )
    print(f"Eindeloze loop:  passed={timeout.passed} kind={timeout.error_kind}")
