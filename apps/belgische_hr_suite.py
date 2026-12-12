"""
ASC-Core Integrated Application: Belgische HR & Verloning Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.bereken_maaltijdcheques import bereken_maaltijdcheques
from src.valideer_rijksregisternummer import valideer_rijksregisternummer

def voer_suite_uit(brutoloon: float, jaartal: float, is_bediende: bool, aantal_dagen: int, kilometers_enkele_reis: float, aantal_dagen_gewerkt: int, aantal_cheques: int, eigen_bijdrage: float, werkgevers_bijdrage: float, rrn: str) -> dict:
    loon = bereken_belastbaar_loon(brutoloon)
    vakantiegeld = bereken_vakantiegeld(jaartal, is_bediende, aantal_dagen)
    fiets = bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt)
    cheques = bereken_maaltijdcheques(aantal_cheques, eigen_bijdrage, werkgevers_bijdrage)
    geldig_rrn = valideer_rijksregisternummer(rrn)
    return {
        "belastbaar_loon": loon,
        "vakantiegeld": vakantiegeld,
        "fietsvergoeding": fiets,
        "maaltijdcheques": cheques,
        "rrn_geldig": geldig_rrn
    }
