"""
ASC-Core Integrated Application: Smart Grid SMPC en Batterij Optimalisatie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving
from src.bereken_optimale_arbitrage import bereken_optimale_arbitrage
from src.enforce_peak_constraints import enforce_peak_constraints
from src.optimaliseer_thuisbatterij_arbitrage_snake import optimaliseer_thuisbatterij_arbitrage_snake
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage

def voer_suite_uit(power_demand: float, battery_soc: float, tariff_limit: float, prices: list, solar_forecast: list, capacity_kwh: float, max_power_kw: float, eta: float, peak_limit_kw: float, base_load: list, pv: list, load: list, capacity: float, rte: float, peak_limit: float, net_load_profile: list, target_peak_kw: float) -> dict:
    smpc = optimize_microgrid_smpc(power_demand, battery_soc, tariff_limit)
    schedule = compute_optimal_schedule(prices, solar_forecast, capacity_kwh, max_power_kw, eta, peak_limit_kw)
    peak, net_load = simulate_peak_shaving(schedule, solar_forecast, base_load)
    arbitrage_1 = bereken_optimale_arbitrage(prices, pv, load, capacity, rte)
    enforced_net, achieved_peak = enforce_peak_constraints(net_load, peak_limit_kw, max_power_kw)
    snake = optimaliseer_thuisbatterij_arbitrage_snake(prices, load, pv, capacity_kwh, rte, peak_limit_kw)
    piekafvlakking = bereken_thuisbatterij_piekafvlakking(net_load_profile, capacity_kwh, max_power_kw, target_peak_kw)
    arbitrage_2 = optimaliseer_thuisbatterij_arbitrage(prices, pv, load, capacity, rte, peak_limit)
    return {
        "smpc": smpc,
        "schedule": schedule,
        "peak_shaving": (peak, net_load),
        "arbitrage_1": arbitrage_1,
        "enforce": (enforced_net, achieved_peak),
        "snake": snake,
        "piekafvlakking": piekafvlakking,
        "arbitrage_2": arbitrage_2
    }
