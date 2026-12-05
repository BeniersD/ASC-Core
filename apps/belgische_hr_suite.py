"""
ASC-Core Integrated Application: Belgische HR en Salaris Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.bereken_maaltijdcheques import bereken_maaltijdcheques
from src.bereken_overuren_toeslag import bereken_overuren_toeslag
from src.valideer_rijksregisternummer import valideer_rijksregisternummer

def voer_suite_uit() -> dict:
    loon = bereken_belastbaar_loon(3000.0)
    vakantiegeld = bereken_vakantiegeld(36000.0, True, 20)
    fiets = bereken_fietsvergoeding(10.0, 20)
    cheques = bereken_maaltijdcheques(20, 2.0, 6.0)
    overuren = bereken_overuren_toeslag(20.0, 5.0, 2.0)
    rrn = valideer_rijksregisternummer("90010112345")
    return {
        "belastbaar_loon": loon,
        "vakantiegeld": vakantiegeld,
        "fietsvergoeding": fiets,
        "maaltijdcheques": cheques,
        "overuren": overuren,
        "rrn_geldig": rrn
    }
