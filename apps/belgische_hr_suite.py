"""
ASC-Core Integrated Application: Belgische HR en Loonadministratie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld

def voer_suite_uit(brutoloon: float, jaartal: float, is_bediende: bool, aantal_dagen: int) -> dict:
    belastbaar = bereken_belastbaar_loon(brutoloon)
    vakantiegeld = bereken_vakantiegeld(jaartal, is_bediende, aantal_dagen)
    return {
        "belastbaar_loon": belastbaar,
        "vakantiegeld": vakantiegeld
    }
