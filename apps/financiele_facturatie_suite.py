"""
ASC-Core Integrated Application: Financiële Facturatie & Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.valideer_iban import valideer_iban
from src.veilige_deling import veilige_deling

def voer_suite_uit():
    btw = bereken_btw(100.0, 21.0)
    offerte = bereken_veilige_offerte("BE68 5390 0754 7034", 100.0, 150.0, 5.0, 10)
    factuur = maak_factuur_overzicht("BE68 5390 0754 7034", 100.0, 21.0)
    iban = valideer_iban("BE68 5390 0754 7034")
    deling = veilige_deling(10.0, 2.0)
    return {
        "btw": btw,
        "offerte": offerte,
        "factuur": factuur,
        "iban": iban,
        "deling": deling
    }
