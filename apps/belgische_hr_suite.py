"""
ASC-Core Integrated Application: Belgische HR en Salaris Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.valideer_rijksregisternummer import valideer_rijksregisternummer

def voer_suite_uit(brutoloon: float, jaartal: float, is_bediende: bool, aantal_dagen: int, rrn: str) -> dict:
    loon_res = bereken_belastbaar_loon(brutoloon)
    vak_res = bereken_vakantiegeld(jaartal, is_bediende, aantal_dagen)
    rrn_res = valideer_rijksregisternummer(rrn)
    return {
        "belastbaar_loon": loon_res,
        "vakantiegeld": vak_res,
        "rrn_geldig": rrn_res
    }
