"""
ASC-Core Integrated Application: Financiële Facturatie en Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht

def voer_suite_uit(iban: str, netto: float, btw_perc: float) -> dict:
    geldig_iban = valideer_iban(iban)
    btw_bedrag = bereken_btw(netto, btw_perc)
    overzicht = maak_factuur_overzicht(iban, netto, btw_perc)
    return {
        "geldig_iban": geldig_iban,
        "btw_bedrag": btw_bedrag,
        "factuur_overzicht": overzicht
    }
