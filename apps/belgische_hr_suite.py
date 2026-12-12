"""
ASC-Core Integrated Application: Belgische HR & Loon Suite
Gegenereerd & Geverifieerd door: openrouter/openrouter/free
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.bereken_maaltijdcheques import bereken_maaltijdcheques
from src.bereken_overuren_toeslag import bereken_overuren_toeslag
from src.valideer_rijksregisternummer import valideer_rijksregisternummer

def voer_suite_uit():
    belastbaar_loon = bereken_belastbaar_loon(brutoloon=2000.0)
    vakantiegeld = bereken_vakantiegeld(jaartal=36000.0, is_bediende=True, aantal_dagen=30)
    fietsvergoeding = bereken_fietsvergoeding(kilometers_enkele_reis=10.0, aantal_dagen_gewerkt=100)
    maaltijdcheques = bereken_maaltijdcheques(aantal_cheques=20, eigen_bijdrage=1.09, werkgevers_bijdrage=6.91)
    overuren_toeslag = bereken_overuren_toeslag(uurloon=20.0, overuren_weekdagen=10.0, overuren_weekend=5.0)
    rijksregisternummer_geldig = valideer_rijksregisternummer(rrn="10000000016")
    return {"belastbaar_loon": belastbaar_loon, "vakantiegeld": vakantiegeld, "fietsvergoeding": fietsvergoeding, "maaltijdcheques": maaltijdcheques, "overuren_toeslag": overuren_toeslag, "rijksregisternummer_geldig": rijksregisternummer_geldig}
