"""
ASC-Core Integrated Application: Vlaamse Energie en Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_capaciteitstarief import bereken_capaciteitstarief

def voer_suite_uit(investering: float, opbrengst: float, zelfverbruik_pct: float, afname: float, injectie: float, verbruik_lijst: list, productie_lijst: list, capaciteit: float, ean: str, kwartierpieken: list, tarief: float) -> dict:
    tvr_res = bereken_tvr(investering, opbrengst, zelfverbruik_pct, afname, injectie)
    sim_res = simuleer_thuisbatterij_dag(verbruik_lijst, productie_lijst, capaciteit)
    ean_res = valideer_ean_code(ean)
    cap_res = bereken_capaciteitstarief(kwartierpieken, tarief)
    return {
        "tvr": tvr_res,
        "simulatie": sim_res,
        "ean_geldig": ean_res,
        "capaciteitstarief": cap_res
    }
