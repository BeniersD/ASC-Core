"""
ASC-Core Integrated Application: Vlaamse Energie en Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from typing import List

def voer_suite_uit(investering: float, opbrengst: float, zelfverbruik_pct: float, afnameprijs: float, injectietarief: float, verbruik: List[float], productie: List[float], capaciteit: float, pieken: List[float], tarief_kw: float) -> dict:
    tvr = bereken_tvr(investering, opbrengst, zelfverbruik_pct, afnameprijs, injectietarief)
    batterij = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit)
    capaciteitstarief = bereken_capaciteitstarief(pieken, tarief_kw)
    return {
        "terugverdientijd_jaren": tvr,
        "batterij_simulatie": batterij,
        "capaciteitstarief": capaciteitstarief
    }
