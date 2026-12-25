"""
ASC-Core Integrated Application: Vlaamse Energie en Zonnepanelen Platform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag

def voer_suite_uit(investering: float, opbrengst: float, zelfverbruik_pct: float, afnameprijs: float, injectietarief: float, verbruik: list, productie: list, capaciteit: float) -> dict:
    tvr = bereken_tvr(investering, opbrengst, zelfverbruik_pct, afnameprijs, injectietarief)
    sim = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit)
    return {
        "terugverdientijd": tvr,
        "simulatie": sim
    }
