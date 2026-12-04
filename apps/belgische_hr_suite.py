"""
ASC-Core Integrated Application: Belgische HR en Loonadministratie Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.bereken_maaltijdcheques import bereken_maaltijdcheques
from src.bereken_overuren_toeslag import bereken_overuren_toeslag

def voer_suite_uit(bedrag: float, rrn: str, brutoloon: float, jaartal: float, is_bediende: bool, aantal_dagen: int, kilometers_enkele_reis: float, aantal_dagen_gewerkt: int, aantal_cheques: int, eigen_bijdrage: float, werkgevers_bijdrage: float, uurloon: float, overuren_weekdagen: float, overuren_weekend: float) -> dict:
    return {
        "btw": bereken_btw(bedrag),
        "rrn_valide": valideer_rijksregisternummer(rrn),
        "belastbaar_loon": bereken_belastbaar_loon(brutoloon),
        "vakantiegeld": bereken_vakantiegeld(jaartal, is_bediende, aantal_dagen),
        "fietsvergoeding": bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt),
        "maaltijdcheques": bereken_maaltijdcheques(aantal_cheques, eigen_bijdrage, werkgevers_bijdrage),
        "overuren_toeslag": bereken_overuren_toeslag(uurloon, overuren_weekdagen, overuren_weekend)
    }
