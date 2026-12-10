"""
ASC-Core Integrated Application: Belgische HR en Loonadministratie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.bereken_maaltijdcheques import bereken_maaltijdcheques

def voer_suite_uit(brutoloon: float, jaartal: float, is_bediende: bool, aantal_dagen: int, kilometers_enkele_reis: float, aantal_dagen_gewerkt: int, aantal_cheques: int, eigen_bijdrage: float, werkgevers_bijdrage: float) -> dict:
    res_loon = bereken_belastbaar_loon(brutoloon)
    res_vakantie = bereken_vakantiegeld(jaartal, is_bediende, aantal_dagen)
    res_fiets = bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt)
    res_maaltijd = bereken_maaltijdcheques(aantal_cheques, eigen_bijdrage, werkgevers_bijdrage)
    return {
        "belastbaar_loon": res_loon,
        "vakantiegeld": res_vakantie,
        "fietsvergoeding": res_fiets,
        "maaltijdcheques": res_maaltijd
    }
