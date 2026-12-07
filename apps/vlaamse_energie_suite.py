"""
ASC-Core Integrated Application: Vlaamse Energie en Thuisbatterij Platform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code

def voer_suite_uit(kwartierpieken_kw: list, investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, ean: str) -> dict:
    cap_tarief = bereken_capaciteitstarief(kwartierpieken_kw)
    tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    sim = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    ean_geldig = valideer_ean_code(ean)
    return {
        "capaciteitstarief": cap_tarief,
        "terugverdientijd": tvr,
        "thuisbatterij_simulatie": sim,
        "ean_geldig": ean_geldig
    }
