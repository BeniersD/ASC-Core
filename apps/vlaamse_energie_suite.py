"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.valideer_ean_code import valideer_ean_code

def voer_suite_uit(investering: float, opbrengst: float, zelfverbruik_pct: float, afname_prijs: float, injectie_tarief: float, verbruik_lijst: list, productie_lijst: list, capaciteit: float, kwartierpieken: list, tarief_kw: float, ean: str) -> dict:
    geldige_ean = valideer_ean_code(ean)
    tvr = bereken_tvr(investering, opbrengst, zelfverbruik_pct, afname_prijs, injectie_tarief)
    batterij_sim = simuleer_thuisbatterij_dag(verbruik_lijst, productie_lijst, capaciteit)
    capaciteitstarief = bereken_capaciteitstarief(kwartierpieken, tarief_kw)
    return {
        "geldige_ean": geldige_ean,
        "terugverdientijd": tvr,
        "batterij_simulatie": batterij_sim,
        "capaciteitstarief": capaciteitstarief
    }
