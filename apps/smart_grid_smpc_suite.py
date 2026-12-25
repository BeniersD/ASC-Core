"""
ASC-Core Integrated Application: Smart Grid SMPC Optimalisatie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.optimize_microgrid_smpc import optimize_microgrid_smpc

def voer_suite_uit(power_demand: float, battery_soc: float, tariff_limit: float) -> dict:
    opt = optimize_microgrid_smpc(power_demand, battery_soc, tariff_limit)
    return {
        "optimal_power": opt
    }
