"""
ASC-Core Integrated Application: Financiële Facturatie en Validatie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.veilige_deling import veilige_deling

def voer_suite_uit(rrn: str, iban: str, netto_bedrag: float, btw_percentage: float, inkoopprijs: float, bruto_verkoopprijs: float, korting_percentage: float, aantal_stuks: int, a: float, b: float) -> dict:
    is_rrn_geldig = valideer_rijksregisternummer(rrn)
    is_iban_geldig = valideer_iban(iban)
    factuur = maak_factuur_overzicht(iban, netto_bedrag, btw_percentage)
    offerte = bereken_veilige_offerte(iban, inkoopprijs, bruto_verkoopprijs, korting_percentage, aantal_stuks)
    deling = veilige_deling(a, b)
    return {
        "is_rrn_geldig": is_rrn_geldig,
        "is_iban_geldig": is_iban_geldig,
        "factuur": factuur,
        "offerte": offerte,
        "deling": deling
    }
