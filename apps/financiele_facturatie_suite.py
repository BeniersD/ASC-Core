"""
ASC-Core Integrated Application: Financiële Facturatie en Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.veilige_deling import veilige_deling

def voer_suite_uit(bedrag: float, percentage: float, iban: str, netto_bedrag: float, btw_percentage: float, inkoopprijs: float, bruto_verkoopprijs: float, korting_percentage: float, aantal_stuks: int, a: float, b: float) -> dict:
    res_btw = bereken_btw(bedrag, percentage)
    res_iban = valideer_iban(iban)
    res_factuur = maak_factuur_overzicht(iban, netto_bedrag, btw_percentage)
    res_offerte = bereken_veilige_offerte(iban, inkoopprijs, bruto_verkoopprijs, korting_percentage, aantal_stuks)
    res_deling = veilige_deling(a, b)
    return {
        "btw": res_btw,
        "iban_geldig": res_iban,
        "factuur": res_factuur,
        "offerte": res_offerte,
        "veilige_deling": res_deling
    }
