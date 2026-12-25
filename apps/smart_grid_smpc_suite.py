"""
ASC-Core Integrated Application: Smart Grid & Batterij Optimalisatie Suite
Gegenereerd & Geverifieerd door: openrouter/openrouter/free
"""

from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.enforce_peak_constraints import enforce_peak_constraints
from src.optimize_microgrid_smpc import optimize_microgrid_smpc

def voer_suite_uit(verbruik: list, productie: list, cap: float, net_power: list, target: float, max_batt: float, demand: float, soc: float, limit: float) -> dict:
    sim = simuleer_thuisbatterij_dag(verbruik, productie, cap)
    adj_p, peak = enforce_peak_constraints(net_power, target, max_batt)
    opt_p = optimize_microgrid_smpc(demand, soc, limit)
    
    return {
        "simulatie": sim,
        "piek_beperking": {"profiel": adj_p, "piek": peak},
        "smpc_optimalisatie": opt_p
    }
