"""
ASC-Core Integrated Application: Financiële Facturatie en Valideringssuite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.veilige_deling import veilige_deling

def voer_suite_uit(bedrag: float, percentage: float, iban: str, netto_bedrag: float, btw_percentage: float, rrn: str, a: float, b: float) -> dict:
    btw_res = bereken_btw(bedrag, percentage)
    iban_res = valideer_iban(iban)
    factuur_res = maak_factuur_overzicht(iban, netto_bedrag, btw_percentage)
    rrn_res = valideer_rijksregisternummer(rrn)
    deling_res = veilige_deling(a, b)
    return {
        "btw": btw_res,
        "iban_geldig": iban_res,
        "factuur": factuur_res,
        "rrn_geldig": rrn_res,
        "veilige_deling": deling_res
    }
