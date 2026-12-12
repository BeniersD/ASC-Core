"""
ASC-Core Integrated Application: Financiële Facturatie & Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte

def voer_suite_uit(bedrag: float, percentage: float, iban: str, netto: float, inkoopprijs: float, bruto_prijs: float, korting: float, stuks: int) -> dict:
    btw = bereken_btw(bedrag, percentage)
    iban_ok = valideer_iban(iban)
    factuur = maak_factuur_overzicht(iban, netto, percentage)
    offerte = bereken_veilige_offerte(iban, inkoopprijs, bruto_prijs, korting, stuks)
    return {
        "btw": btw,
        "iban_geldig": iban_ok,
        "factuur": factuur,
        "offerte": offerte
    }
