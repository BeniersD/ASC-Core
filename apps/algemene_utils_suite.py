"""
ASC-Core Integrated Application: Algemene Hulpprogramma's en Systeem Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.task_001 import veilige_deling

def voer_suite_uit(a: float, b: float) -> dict:
    res1 = veilige_deling(a, b)
    res2 = veilige_deling(a, 0.0)
    return {
        "normale_deling": res1,
        "veilige_deling_nul": res2
    }
