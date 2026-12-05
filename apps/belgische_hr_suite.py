"""
ASC-Core Integrated Application: Belgische HR, Loon & Vergoedingen Platform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.bereken_maaltijdcheques import bereken_maaltijdcheques
from src.bereken_overuren_toeslag import bereken_overuren_toeslag

def voer_suite_uit() -> dict:
    rrn = valideer_rijksregisternummer("00010100157")
    loon = bereken_belastbaar_loon(3000.0)
    vakantie = bereken_vakantiegeld(36000.0, True, 20)
    fiets = bereken_fietsvergoeding(10.0, 200, 2500.0)
    maaltijd = bereken_maaltijdcheques(20, 2.0, 6.0)
    overuren = bereken_overuren_toeslag(20.0, 5.0, 2.0)
    return {
        "rrn": rrn,
        "loon": loon,
        "vakantie": vakantie,
        "fiets": fiets,
        "maaltijd": maaltijd,
        "overuren": overuren
    }
