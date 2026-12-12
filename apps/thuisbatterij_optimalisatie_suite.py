"""
ASC-Core Integrated Application: Thuisbatterij Optimalisatie & Piekafvlakking Suite
Gegenereerd & Geverifieerd door: openrouter/openrouter/free
"""

from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving
from src.bereken_optimale_arbitrage import bereken_optimale_arbitrage
from src.enforce_peak_constraints import enforce_peak_constraints
from src.optimaliseer_thuisbatterij_arbitrage_snake import optimaliseer_thuisbatterij_arbitrage_snake
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage

def voer_suite_uit():
    microgrid = optimize_microgrid_smpc(power_demand=3.0, battery_soc=0.5, tariff_limit=5.0)
    schema = compute_optimal_schedule(prices=[0.1, 0.2], solar_forecast=[1.0, 6.0], capacity_kwh=10.0, max_power_kw=5.0, eta=0.9, peak_limit_kw=None)
    piek = simulate_peak_shaving(schedule=[(0.0, 0.0), (0.0, 0.0)], solar_forecast=[1.0, 0.0], base_load=[3.0, 4.0])
    arbitrage = bereken_optimale_arbitrage(prices=[0.1, 0.3], pv=[0.0, 0.0], load=[1.0, 1.0], capacity=10.0, rte=0.9)
    piekbeperking = enforce_peak_constraints(net_power=[2.0, 6.0, 4.0], target_peak=4.0, max_batt_power=1.0)
    snake = optimaliseer_thuisbatterij_arbitrage_snake(prijzen=[0.1, 0.2], verbruik=[2.0, 1.0], opwek=[0.0, 3.0], capacity_kwh=10.0, rte=0.9, peak_limit_kw=5.0)
    piekafvlakking = bereken_thuisbatterij_piekafvlakking(net_load_profile=[2.0, 6.0], max_capacity_kwh=10.0, max_power_kw=4.0, target_peak_kw=4.0)
    optimalisatie = optimaliseer_thuisbatterij_arbitrage(prices=[0.1, 0.5], pv=[3.0, 0.0], load=[1.0, 2.0], capacity=10.0, rte=1.0, peak_limit=0.3)
    return {"microgrid": microgrid, "schema": schema, "piek": piek, "arbitrage": arbitrage, "piekbeperking": piekbeperking, "snake": snake, "piekafvlakking": piekafvlakking, "optimalisatie": optimalisatie}
