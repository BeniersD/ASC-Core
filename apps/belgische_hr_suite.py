"""
ASC-Core Integrated Application: Belgische HR en Loonadministratie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding

def voer_suite_uit(rrn: str, brutoloon: float, jaartal: float, is_bediende: bool, aantal_dagen: int, kilometers_enkele_reis: float, aantal_dagen_gewerkt: int, jaarlijks_plafond: float) -> dict:
    rrn_geldig = valideer_rijksregisternummer(rrn)
    belastbaar = bereken_belastbaar_loon(brutoloon)
    vakantiegeld = bereken_vakantiegeld(jaartal, is_bediende, aantal_dagen)
    fiets = bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt, jaarlijks_plafond)
    return {
        "rrn_geldig": rrn_geldig,
        "belastbaar_loon": belastbaar,
        "vakantiegeld": vakantiegeld,
        "fietsvergoeding": fiets
    }
