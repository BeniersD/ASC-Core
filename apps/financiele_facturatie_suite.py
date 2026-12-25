"""
ASC-Core Integrated Application: Financiële Facturatie & Validatie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.valideer_iban import valideer_iban
from src.bereken_btw import bereken_btw
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.veilige_deling import veilige_deling

def voer_suite_uit(iban: str, netto: float, btw_perc: float, inkoop: float, bruto: float, korting: float, stuks: int, a: float, b: float) -> dict:
    iban_valide = valideer_iban(iban)
    btw_bedrag = bereken_btw(netto, btw_perc)
    factuur = maak_factuur_overzicht(iban, netto, btw_perc)
    offerte = bereken_veilige_offerte(iban, inkoop, bruto, korting, stuks)
    deling = veilige_deling(a, b)
    return {
        "iban_geldig": iban_valide,
        "btw": btw_bedrag,
        "factuur_overzicht": factuur,
        "veilige_offerte": offerte,
        "veilige_deling": deling
    }
