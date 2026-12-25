"""
ASC-Core Integrated Application: Belgische HR & Verloning Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_fietsvergoeding import bereken_fietsvergoeding

def voer_suite_uit(brutoloon: float, kilometers_enkele_reis: float, aantal_dagen_gewerkt: int) -> dict:
    loon = bereken_belastbaar_loon(brutoloon)
    fiets = bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt)
    return {"belastbaar_loon": loon, "fietsvergoeding": fiets}
