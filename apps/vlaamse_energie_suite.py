"""
ASC-Core Integrated Application: Vlaamse Energie en Duurzaamheid Platform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp

def voer_suite_uit(kwartierpieken_kw: list, tarief_per_kw: float, investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, inkomenscategorie: str, factuurbedrag_excl_btw: float, beschrijvende_afnemer: bool) -> dict:
    capaciteitstarief = bereken_capaciteitstarief(kwartierpieken_kw, tarief_per_kw)
    tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    thuisbatterij = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    premie = bereken_mijnverbouwpremie_warmtepomp(inkomenscategorie, factuurbedrag_excl_btw, beschrijvende_afnemer)
    return {
        "capaciteitstarief": capaciteitstarief,
        "tvr": tvr,
        "thuisbatterij": thuisbatterij,
        "premie": premie
    }
