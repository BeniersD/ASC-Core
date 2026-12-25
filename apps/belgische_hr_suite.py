"""
ASC-Core Integrated Application: Belgische HR en Salaris Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_fietsvergoeding import bereken_fietsvergoeding

def voer_suite_uit(brutoloon: float, kilometers_enkele_reis: float, aantal_dagen_gewerkt: float, jaarlijks_plafond: float = 2500.0) -> dict:
    loon_resultaat = bereken_belastbaar_loon(brutoloon)
    fiets_resultaat = bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt, jaarlijks_plafond)
    return {
        "belastbaar_loon": loon_resultaat,
        "fietsvergoeding": fiets_resultaat
    }
