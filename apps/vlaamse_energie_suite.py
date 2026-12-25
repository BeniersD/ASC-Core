"""
ASC-Core Integrated Application: Vlaamse Energie en Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_capaciteitstarief import bereken_capaciteitstarief

def voer_suite_uit(investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, ean: str, kwartierpieken_kw: list, tarief_per_kw: float) -> dict:
    tvr_res = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    bat_res = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    ean_res = valideer_ean_code(ean)
    cap_res = bereken_capaciteitstarief(kwartierpieken_kw, tarief_per_kw)
    return {
        "tvr": tvr_res,
        "batterij": bat_res,
        "ean_geldig": ean_res,
        "capaciteitstarief": cap_res
    }
