"""
ASC-Core Integrated Application: Vlaamse Energie, Zonnepanelen & Premies Suite
Gegenereerd & Geverifieerd door: openrouter/particle-ai/particle-1:free
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp

def voer_suite_uit(kwartierpieken_kw: list, tarief_per_kw: float, investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, ean: str, inkomenscategorie: str, factuurbedrag_excl_btw: float, beschrijvende_afnemer: bool) -> dict:
    return {
        'capaciteitstarief': bereken_capaciteitstarief(kwartierpieken_kw, tarief_per_kw),
        'tvr': bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh),
        'thuisbatterij': simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh),
        'ean_geldig': valideer_ean_code(ean),
        'warmtepomppremie': bereken_mijnverbouwpremie_warmtepomp(inkomenscategorie, factuurbedrag_excl_btw, beschrijvende_afnemer),
    }
