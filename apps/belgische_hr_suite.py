"""
ASC-Core Integrated Application: Belgische HR & Payroll Suite
Gegenereerd & Geverifieerd door: openrouter/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
"""

from src.bereken_btw import bereken_btw
from src.bereken_belastbaar_loon import bereken_belastbaar_loon

def voer_suite_uit() -> dict:
    result_btw = bereken_btw(150.0)
    result_loon = bereken_belastbaar_loon(2000.0)
    return {
        "bereken_btw": result_btw,
        "bereken_belastbaar_loon": result_loon
    }
