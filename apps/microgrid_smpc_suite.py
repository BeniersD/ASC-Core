"""
ASC-Core Integrated Application: Microgrid SMPC en Batterij Optimalisatie Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving
from src.bereken_optimale_arbitrage import bereken_optimale_arbitrage

def voer_suite_uit(power_demand: float, battery_soc: float, tariff_limit: float, prices: list, solar_forecast: list, capacity_kwh: float, max_power_kw: float, eta: float, peak_limit_kw: float, base_load: list, pv: list, load: list, capacity: float, rte: float) -> dict:
    smpc = optimize_microgrid_smpc(power_demand, battery_soc, tariff_limit)
    schedule = compute_optimal_schedule(prices, solar_forecast, capacity_kwh, max_power_kw, eta, peak_limit_kw)
    peak, net_load = simulate_peak_shaving(schedule, solar_forecast, base_load)
    arbitrage = bereken_optimale_arbitrage(prices, pv, load, capacity, rte)
    return {
        "smpc": smpc,
        "schedule": schedule,
        "peak": peak,
        "arbitrage": arbitrage
    }
