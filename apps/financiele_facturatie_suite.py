"""
ASC-Core Integrated Application: Financiële Facturatie en Valideer Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht

def voer_suite_uit(iban: str, netto_bedrag: float, btw_percentage: float = 21.0) -> dict:
    iban_geldig = valideer_iban(iban)
    factuur = maak_factuur_overzicht(iban, netto_bedrag, btw_percentage)
    return {
        "iban_geldig": iban_geldig,
        "factuur_overzicht": factuur
    }
