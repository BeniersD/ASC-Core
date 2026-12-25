"""
ASC-Core Integrated Application: Belgische HR en Loonadministratie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.bereken_maaltijdcheques import bereken_maaltijdcheques
from src.valideer_rijksregisternummer import valideer_rijksregisternummer

def voer_suite_uit() -> dict:
    loon = bereken_belastbaar_loon(3000.0)
    vakantiegeld = bereken_vakantiegeld(36000.0, True, 20)
    fiets = bereken_fietsvergoeding(10.0, 200, 2500.0)
    cheques = bereken_maaltijdcheques(20, 2.0, 6.0)
    rrn = valideer_rijksregisternummer("70121200741")
    return {
        "loon": loon,
        "vakantiegeld": vakantiegeld,
        "fiets": fiets,
        "cheques": cheques,
        "rrn": rrn
    }
