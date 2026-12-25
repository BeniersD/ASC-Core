"""
ASC-Core Integrated Application: Financiële Facturatie en Validatie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.veilige_deling import veilige_deling

def voer_suite_uit(bedrag: float, iban: str, netto: float, btw_perc: float, inkoop: float, bruto: float, korting: float, aantal: int, a: float, b: float) -> dict:
    btw = bereken_btw(bedrag, btw_perc)
    iban_ok = valideer_iban(iban)
    factuur = maak_factuur_overzicht(iban, netto, btw_perc)
    offerte = bereken_veilige_offerte(iban, inkoop, bruto, korting, aantal)
    deling = veilige_deling(a, b)
    return {
        "btw": btw,
        "iban_ok": iban_ok,
        "factuur": factuur,
        "offerte": offerte,
        "deling": deling
    }
