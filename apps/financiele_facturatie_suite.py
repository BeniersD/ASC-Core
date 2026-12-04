"""
ASC-Core Integrated Application: Financiële Facturatie & Veilige Offertes Suite
Gegenereerd & Geverifieerd door: openrouter/particle-ai/particle-1:free
"""

import sys as _sys
import types as _types

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban

_issue_1 = _types.ModuleType('src.issue_1')
_issue_1.bereken_btw = bereken_btw
_sys.modules['src.issue_1'] = _issue_1

_issue_2 = _types.ModuleType('src.issue_2')
_issue_2.valideer_iban = valideer_iban
_sys.modules['src.issue_2'] = _issue_2

from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.task_001 import veilige_deling

def voer_suite_uit(iban: str, netto_bedrag: float, btw_percentage: float, inkoopprijs: float, bruto_verkoopprijs: float, korting_percentage: float, aantal_stuks: int, a: float, b: float) -> dict:
    return {
        'btw': bereken_btw(netto_bedrag, btw_percentage),
        'iban_geldig': valideer_iban(iban),
        'factuur': maak_factuur_overzicht(iban, netto_bedrag, btw_percentage),
        'veilige_offerte': bereken_veilige_offerte(iban, inkoopprijs, bruto_verkoopprijs, korting_percentage, aantal_stuks),
        'veilige_deling': veilige_deling(a, b),
    }
