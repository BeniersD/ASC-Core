"""
ASC-Core Integrated Application: Vlaamse Energie en Thuisbatterij Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag

def voer_suite_uit(kwartierpieken: list, tarief: float, inv: float, jaaropbr: float, zelfv_pct: float, afname: float, injectie: float, verbruik: list, productie: list, cap: float) -> dict:
    cap_tarief = bereken_capaciteitstarief(kwartierpieken, tarief)
    tvr = bereken_tvr(inv, jaaropbr, zelfv_pct, afname, injectie)
    simulatie = simuleer_thuisbatterij_dag(verbruik, productie, cap)
    return {
        "capaciteitstarief": cap_tarief,
        "tvr": tvr,
        "simulatie": simulatie
    }
