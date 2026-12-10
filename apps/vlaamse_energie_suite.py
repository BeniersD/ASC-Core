"""
ASC-Core Integrated Application: Vlaamse Energie en Zonnepanelen Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag

def voer_suite_uit(kwartierpieken_kw: list, investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float) -> dict:
    res_cap = bereken_capaciteitstarief(kwartierpieken_kw)
    res_tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    res_bat = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    return {
        "capaciteitstarief": res_cap,
        "terugverdientijd": res_tvr,
        "thuisbatterij_dag": res_bat
    }
