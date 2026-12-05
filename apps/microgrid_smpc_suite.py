"""
ASC-Core Integrated Application: Microgrid SMPC en Batterij Optimalisatie Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving
from src.bereken_optimale_arbitrage import bereken_optimale_arbitrage
from src.enforce_peak_constraints import enforce_peak_constraints
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage

def voer_suite_uit() -> dict:
    opt_smpc = optimize_microgrid_smpc(5.0, 0.5, 10.0)
    sched = compute_optimal_schedule([0.1], [1.0], 5.0, 2.0, 0.95, 5.0)
    peak, load_series = simulate_peak_shaving([(0.0, 0.0)], [1.0], [3.0], 15)
    arbitrage = bereken_optimale_arbitrage([0.1], [1.0], [2.0], 5.0, 0.95)
    enforced_p, achieved_p = enforce_peak_constraints([5.0, 3.0], 4.0, 2.0)
    piekafvlakking_res = bereken_thuisbatterij_piekafvlakking([5.0, 3.0], 5.0, 2.0, 4.0)
    opt_arbitrage = optimaliseer_thuisbatterij_arbitrage([0.1], [1.0], [2.0], 5.0, 0.95, 4.0)
    return {
        "opt_smpc": opt_smpc,
        "sched": sched,
        "peak": peak,
        "arbitrage": arbitrage,
        "enforced_p": enforced_p,
        "piekafvlakking": piekafvlakking_res,
        "opt_arbitrage": opt_arbitrage
    }
