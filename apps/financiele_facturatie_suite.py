"""
ASC-Core Integrated Application: Financiële Facturatie & Validatie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban

def voer_suite_uit(iban: str, bedrag: float, percentage: float) -> dict:
    geldig = valideer_iban(iban)
    btw = bereken_btw(bedrag, percentage)
    return {"iban_geldig": geldig, "btw_bedrag": btw}
