"""
ASC-Core Integrated Application: Financiële Facturatie en Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte

def voer_suite_uit(iban: str, netto: float, btw: float, inkoop: float, verkoopprijs: float, korting: float, aantal: int) -> dict:
    factuur = maak_factuur_overzicht(iban, netto, btw)
    offerte = bereken_veilige_offerte(iban, inkoop, verkoopprijs, korting, aantal)
    return {
        "factuur_overzicht": factuur,
        "veilige_offerte": offerte
    }
