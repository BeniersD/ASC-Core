"""
ASC-Core Integrated Application: Financiële Facturatie en Offertes
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.valideer_iban import valideer_iban
from src.veilige_deling import veilige_deling

def voer_suite_uit(bedrag: float, pct: float, iban: str, inkoop: float, bruto: float, korting: int, stuks: int, netto: float, a: float, b: float) -> dict:
    btw = bereken_btw(bedrag, pct)
    offerte = bereken_veilige_offerte(iban, inkoop, bruto, korting, stuks)
    factuur = maak_factuur_overzicht(iban, netto, pct)
    iban_ok = valideer_iban(iban)
    deling = veilige_deling(a, b)
    return {
        "btw": btw,
        "offerte": offerte,
        "factuur": factuur,
        "iban_geldig": iban_ok,
        "veilige_deling": deling
    }
