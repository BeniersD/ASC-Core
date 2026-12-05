"""
ASC-Core Integrated Application: Vlaamse Energie & Thuisbatterij Platform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_capaciteitstarief import bereken_capaciteitstarief

def voer_suite_uit(investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, kwartierpieken_kw: list, tarief_per_kw: float) -> dict:
    tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    batterij_sim = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    capaciteitstarief = bereken_capaciteitstarief(kwartierpieken_kw, tarief_per_kw)
    return {
        "tvr": tvr,
        "batterij_sim": batterij_sim,
        "capaciteitstarief": capaciteitstarief
    }
