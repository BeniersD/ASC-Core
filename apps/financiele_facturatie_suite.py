"""
ASC-Core Integrated Application: Financiële Facturatie en Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.veilige_deling import veilige_deling

def voer_suite_uit(iban: str, netto_bedrag: float, inkoopprijs: float, bruto_verkoopprijs: float, korting_percentage: float, aantal_stuks: int, a: float, b: float) -> dict:
    iban_geldig = valideer_iban(iban)
    factuur = maak_factuur_overzicht(iban, netto_bedrag)
    offerte = bereken_veilige_offerte(iban, inkoopprijs, bruto_verkoopprijs, korting_percentage, aantal_stuks)
    deling = veilige_deling(a, b)
    return {
        "iban_geldig": iban_geldig,
        "factuur": factuur,
        "offerte": offerte,
        "deling": deling
    }
