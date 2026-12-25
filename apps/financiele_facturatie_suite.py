"""
ASC-Core Integrated Application: Financiële Facturatie en Offerte Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.veilige_deling import veilige_deling
from src.optimize_microgrid_smpc import optimize_microgrid_smpc

def voer_suite_uit(bedrag: float, iban: str, netto_bedrag: float, inkoopprijs: float, bruto_verkoopprijs: float, korting_percentage: float, aantal_stuks: int, a: float, b: float, power_demand: float, battery_soc: float, tariff_limit: float) -> dict:
    return {
        "btw": bereken_btw(bedrag, 21.0),
        "iban_geldig": valideer_iban(iban),
        "factuur": maak_factuur_overzicht(iban, netto_bedrag, 21.0),
        "offerte": bereken_veilige_offerte(iban, inkoopprijs, bruto_verkoopprijs, korting_percentage, aantal_stuks),
        "veilige_deling": veilige_deling(a, b),
        "smpc": optimize_microgrid_smpc(power_demand, battery_soc, tariff_limit)
    }
