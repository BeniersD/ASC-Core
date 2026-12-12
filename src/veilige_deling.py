"""
ASC-Core — veilige_deling (task_001)
Deelt a door b. Retourneert 0.0 als b == 0.
"""
from __future__ import annotations


def veilige_deling(a: float, b: float) -> float:
    """Deelt a door b. Retourneert 0.0 als b == 0 (geen crash)."""
    if b == 0:
        return 0.0
    return a / b
