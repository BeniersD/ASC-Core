"""
ASC-Core Integrated Application: Vlaamse Energie en Slim Netwerk Platform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp

def voer_suite_uit(kwartierpieken: list, investering: float, opbrengst: float, zelfverbruik: float, afnameprijs: float, injectietarief: float, verbruik: list, productie: list, capaciteit: float, ean: str, categorie: str, factuur: float, beschut: bool) -> dict:
    cap_tarief = bereken_capaciteitstarief(kwartierpieken)
    tvr = bereken_tvr(investering, opbrengst, zelfverbruik, afnameprijs, injectietarief)
    sim = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit)
    val_ean = valideer_ean_code(ean)
    premie = bereken_mijnverbouwpremie_warmtepomp(categorie, factuur, beschut)
    return {
        "capaciteitstarief": cap_tarief,
        "tvr": tvr,
        "simulatie": sim,
        "valideer_ean": val_ean,
        "premie": premie
    }
