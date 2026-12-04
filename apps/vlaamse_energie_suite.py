"""
ASC-Core Integrated Application: Vlaamse Energie en Microgrid Optimalisatie Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from typing import List, Optional
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving

def voer_suite_uit(kwartierpieken_kw: List[float], tarief_per_kw: float, investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: List[float], productie: List[float], capaciteit_kwh: float, inkomenscategorie: str, factuurbedrag_excl_btw: float, beschrijvende_afnemer: bool, prices: List[float], solar_forecast: List[float], max_power_kw: float, eta: float, peak_limit_kw: Optional[float], base_load: List[float]) -> dict:
    capaciteitstarief = bereken_capaciteitstarief(kwartierpieken_kw, tarief_per_kw)
    tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    batterij = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    premie = bereken_mijnverbouwpremie_warmtepomp(inkomenscategorie, factuurbedrag_excl_btw, beschrijvende_afnemer)
    schedule = compute_optimal_schedule(prices, solar_forecast, capaciteit_kwh, max_power_kw, eta, peak_limit_kw)
    peak_res, net_load = simulate_peak_shaving(schedule, solar_forecast, base_load)
    return {
        "capaciteitstarief": capaciteitstarief,
        "tvr": tvr,
        "batterij": batterij,
        "premie": premie,
        "schedule": schedule,
        "peak_shaving": (peak_res, net_load)
    }
