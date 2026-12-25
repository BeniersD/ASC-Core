"""
ASC-Core Integrated Application: Financiële Facturatie en Offertes Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.veilige_deling import veilige_deling

def voer_suite_uit(bedrag: float, percentage: float, iban: str, a: float, b: float) -> dict:
    btw = bereken_btw(bedrag, percentage)
    geldig = valideer_iban(iban)
    deling = veilige_deling(a, b)
    return {
        "btw": btw,
        "iban_geldig": geldig,
        "veilige_deling": deling
    }
