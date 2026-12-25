"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag

def voer_suite_uit(investering: float, opbrengst: float, zelfverbruik: float, afname: float, injectie: float, verbruik: list, productie: list, cap: float) -> dict:
    tvr = bereken_tvr(investering, opbrengst, zelfverbruik, afname, injectie)
    sim = simuleer_thuisbatterij_dag(verbruik, productie, cap)
    return {"tvr": tvr, "simulatie": sim}
