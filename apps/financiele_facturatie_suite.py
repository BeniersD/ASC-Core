"""
ASC-Core Integrated Application: Financiele Facturatie Suite
Gegenereerd & Geverifieerd door: openrouter/openrouter/free
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban

def voer_suite_uit():
    btw = bereken_btw(bedrag=100.0, percentage=21.0)
    iban_geldig = valideer_iban(iban="BE68539007547034")
    totaal = round(100.0 + btw, 2)
    return {"btw": btw, "iban_geldig": iban_geldig, "totaal": totaal}
