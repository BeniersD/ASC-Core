"""
ASC-Core Integrated Application: Microgrid SMPC & Batterij Optimalisatie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_optimale_arbitrage import bereken_optimale_arbitrage
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking
from src.compute_optimal_schedule import compute_optimal_schedule
from src.enforce_peak_constraints import enforce_peak_constraints
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage
from src.optimaliseer_thuisbatterij_arbitrage_snake import optimaliseer_thuisbatterij_arbitrage_snake
from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.simulate_peak_shaving import simulate_peak_shaving

def voer_suite_uit():
    arbitrage = bereken_optimale_arbitrage([10.0, 20.0], [5.0, 0.0], [2.0, 3.0], 10.0, 0.9)
    piek_afvlakking = bereken_thuisbatterij_piekafvlakking([5.0, 2.0], 10.0, 5.0, 3.0)
    optimal_schedule = compute_optimal_schedule([10.0, 20.0], [5.0, 3.0], 10.0, 5.0, 0.9, 4.0)
    enforce = enforce_peak_constraints([5.0, 2.0], 3.0, 2.0)
    opt_arb = optimaliseer_thuisbatterij_arbitrage([10.0, 20.0], [5.0, 0.0], [2.0, 3.0], 10.0, 0.9, 5.0)
    opt_snake = optimaliseer_thuisbatterij_arbitrage_snake([10.0, 20.0], [2.0, 3.0], [5.0, 0.0], 10.0, 0.9, 5.0)
    opt_smpc = optimize_microgrid_smpc(3.0, 0.5, 5.0)
    sim_peak = simulate_peak_shaving([(1.0, 0.0), (0.0, 1.0)], [2.0, 2.0], [3.0, 3.0])
    return {
        "arbitrage": arbitrage,
        "piek_afvlakking": piek_afvlakking,
        "optimal_schedule": optimal_schedule,
        "enforce": enforce,
        "opt_arb": opt_arb,
        "opt_snake": opt_snake,
        "opt_smpc": opt_smpc,
        "sim_peak": sim_peak
    }
