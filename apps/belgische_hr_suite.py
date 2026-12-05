"""
ASC-Core Integrated Application: Belgische HR & Vergoedingen Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.valideer_rijksregisternummer import valideer_rijksregisternummer

def voer_suite_uit(brutoloon: float, kilometers_enkele_reis: float, aantal_dagen_gewerkt: float, jaarlijks_plafond: float, rrn: str) -> dict:
    belastbaar = bereken_belastbaar_loon(brutoloon)
    fiets = bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt, jaarlijks_plafond)
    rrn_geldig = valideer_rijksregisternummer(rrn)
    return {
        "belastbaar_loon": belastbaar,
        "fietsvergoeding": fiets,
        "rrn_geldig": rrn_geldig
    }
