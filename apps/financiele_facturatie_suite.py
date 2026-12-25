"""
ASC-Core Integrated Application: Financiële Facturatie & Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.veilige_deling import veilige_deling

def voer_suite_uit() -> dict:
    btw = bereken_btw(100.0, 21.0)
    iban_geldig = valideer_iban("BE68539007547034")
    factuur = maak_factuur_overzicht("BE68539007547034", 100.0, 21.0)
    offerte = bereken_veilige_offerte("BE68539007547034", 80.0, 100.0, 5.0, 10)
    deling = veilige_deling(10.0, 2.0)
    return {
        "btw": btw,
        "iban_geldig": iban_geldig,
        "factuur": factuur,
        "offerte": offerte,
        "deling": deling
    }
