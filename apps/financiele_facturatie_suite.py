"""
ASC-Core Integrated Application: Financiële Facturatie en Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.veilige_deling import veilige_deling

def voer_suite_uit():
    btw = bereken_btw(100.0, 21.0)
    iban_ok = valideer_iban("BE12345678901234")
    factuur = maak_factuur_overzicht("BE12345678901234", 100.0, 21.0)
    offerte = bereken_veilige_offerte("BE12345678901234", 80.0, 100.0, 5.0, 10)
    deling = veilige_deling(10.0, 2.0)
    return {
        "btw": btw,
        "iban_ok": iban_ok,
        "factuur": factuur,
        "offerte": offerte,
        "deling": deling
    }
