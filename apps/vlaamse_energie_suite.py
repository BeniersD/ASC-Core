"""
ASC-Core Integrated Application: Vlaamse Energie & Thuisbatterij Management Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage

def voer_suite_uit(kwartierpieken: list, tarief_kw: float, inv: float, jaar_opbr: float, zelf_pct: float, afn_p: float, inj_p: float, verbruik: list, prod: list, cap: float, inc: str, factuur: float, beschr: bool, prices: list, rte: float, peak_limit: float) -> dict:
    cap_tarief = bereken_capaciteitstarief(kwartierpieken, tarief_kw)
    tvr = bereken_tvr(inv, jaar_opbr, zelf_pct, afn_p, inj_p)
    sim = simuleer_thuisbatterij_dag(verbruik, prod, cap)
    premie = bereken_mijnverbouwpremie_warmtepomp(inc, factuur, beschr)
    arbitrage = optimaliseer_thuisbatterij_arbitrage(prices, prod, verbruik, cap, rte, peak_limit)
    return {
        "capaciteitstarief": cap_tarief,
        "terugverdientijd": tvr,
        "batterij_simulatie": sim,
        "verbouwpremie": premie,
        "arbitrage": arbitrage
    }
