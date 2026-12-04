"""
ASC-Core Integrated Application: Belgische Loon & HR Suite
Gegenereerd & Geverifieerd door: openrouter/nvidia/nemotron-3.5-lightning:free
"""

from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_overuren_toeslag import bereken_overuren_toeslag
from src.bereken_maaltijdcheques import bereken_maaltijdcheques
bereken_belastbaar_loon(3000.0)
bereken_vakantiegeld(2023, False, 20)
bereken_overuren_toeslag(25.0, 10.0, 5.0)
bereken_maaltijdcheques(10, 1.50, 0.90)
def voer_suite_uit():
    return {
        'belastbaar_loon': bereken_belastbaar_loon(3000.0),
        'vakantiegeld': bereken_vakantiegeld(2023, False, 20),
        'overuren_toeslag': bereken_overuren_toeslag(25.0, 10.0, 5.0),
        'maaltijdcheques': bereken_maaltijdcheques(10, 1.50, 0.90)
    }
