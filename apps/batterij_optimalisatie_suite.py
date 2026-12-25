"""
ASC-Core Integrated Application: Thuisbatterij Optimalisatie en Piekbeheersing Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking
from src.enforce_peak_constraints import enforce_peak_constraints
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage

def voer_suite_uit(net_load_profile: list, max_capacity_kwh: float, max_power_kw: float, target_peak_kw: float, net_power: list, target_peak: float, max_batt_power: float, prices: list, pv: list, load: list, capacity: float, rte: float, peak_limit: float) -> dict:
    piekafvlakking = bereken_thuisbatterij_piekafvlakking(net_load_profile, max_capacity_kwh, max_power_kw, target_peak_kw)
    piek_beperking = enforce_peak_constraints(net_power, target_peak, max_batt_power)
    arbitrage = optimaliseer_thuisbatterij_arbitrage(prices, pv, load, capacity, rte, peak_limit)
    return {
        "piekafvlakking": piekafvlakking,
        "piek_beperking": piek_beperking,
        "arbitrage": arbitrage
    }
