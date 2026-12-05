"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.valideer_ean_code import valideer_ean_code

def voer_suite_uit(investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, kwartierpieken_kw: list, ean: str) -> dict:
    tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    batterij = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    capaciteitstarief = bereken_capaciteitstarief(kwartierpieken_kw)
    ean_geldig = valideer_ean_code(ean)
    return {
        "tvr": tvr,
        "batterij": batterij,
        "capaciteitstarief": capaciteitstarief,
        "ean_geldig": ean_geldig
    }
