"""
ASC-Core Integrated Application: Vlaamse Energie & Thuisbatterij Platform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_capaciteitstarief import bereken_capaciteitstarief

def voer_suite_uit(investering: float, opbrengst: float, zelfverbruik_pct: float, afname: float, injectie: float, verbruik_lijst: list, productie_lijst: list, cap: float, ean: str, kwartieren: list, tarief: float) -> dict:
    tvr = bereken_tvr(investering, opbrengst, zelfverbruik_pct, afname, injectie)
    batterij = simuleer_thuisbatterij_dag(verbruik_lijst, productie_lijst, cap)
    ean_val = valideer_ean_code(ean)
    cap_tarief = bereken_capaciteitstarief(kwartieren, tarief)
    return {
        "tvr": tvr,
        "batterij_sim": batterij,
        "ean_geldig": ean_val,
        "capaciteitstarief": cap_tarief
    }
