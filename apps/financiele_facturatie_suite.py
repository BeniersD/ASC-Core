"""
ASC-Core Integrated Application: Financiële Facturatie en BTW Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte

def voer_suite_uit(iban: str, netto_bedrag: float, btw_percentage: float, inkoopprijs: float, bruto_verkoopprijs: float, korting_percentage: float, aantal_stuks: int) -> dict:
    btw_res = bereken_btw(netto_bedrag, btw_percentage)
    iban_res = valideer_iban(iban)
    factuur_res = maak_factuur_overzicht(iban, netto_bedrag, btw_percentage)
    offerte_res = bereken_veilige_offerte(iban, inkoopprijs, bruto_verkoopprijs, korting_percentage, aantal_stuks)
    return {
        "btw": btw_res,
        "iban_geldig": iban_res,
        "factuur": factuur_res,
        "offerte": offerte_res
    }
