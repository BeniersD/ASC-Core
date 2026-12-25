"""
ASC-Core Integrated Application: Vlaamse Energie en Thuisbatterij Platform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage

def voer_suite_uit(kwartierpieken_kw: list, investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, ean: str, inkomenscategorie: str, factuurbedrag_excl_btw: float, beschrijvende_afnemer: bool, prices: list, pv: list, load: list, capacity: float, rte: float, peak_limit: float) -> dict:
    res_cap = bereken_capaciteitstarief(kwartierpieken_kw)
    res_tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    res_sim = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    res_ean = valideer_ean_code(ean)
    res_premie = bereken_mijnverbouwpremie_warmtepomp(inkomenscategorie, factuurbedrag_excl_btw, beschrijvende_afnemer)
    res_arb = optimaliseer_thuisbatterij_arbitrage(prices, pv, load, capacity, rte, peak_limit)
    return {
        "capaciteitstarief": res_cap,
        "terugverdientijd": res_tvr,
        "simulatie": res_sim,
        "ean_geldig": res_ean,
        "premie": res_premie,
        "arbitrage": res_arb
    }
