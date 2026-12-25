"""
ASC-Core Integrated Application: Vlaamse Energie en Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving
from src.bereken_optimale_arbitrage import bereken_optimale_arbitrage
from src.enforce_peak_constraints import enforce_peak_constraints
from src.optimaliseer_thuisbatterij_arbitrage_snake import optimaliseer_thuisbatterij_arbitrage_snake
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage

def voer_suite_uit():
    cap = bereken_capaciteitstarief([3.0] * 35040, 41.50)
    tvr = bereken_tvr(5000.0, 4000.0, 0.6, 0.30, 0.10)
    sim = simuleer_thuisbatterij_dag([1.0]*24, [1.0]*24, 5.0)
    ean = valideer_ean_code("541448860000000010")
    premie = bereken_mijnverbouwpremie_warmtepomp("laag", 5000.0, True)
    smpc = optimize_microgrid_smpc(3.0, 0.5, 5.0)
    schedule = compute_optimal_schedule([0.2], [1.0], 5.0, 3.0, 0.95, 5.0)
    peak, series = simulate_peak_shaving([(0.0, 0.0)], [1.0], [2.0], 15)
    arbitrage = bereken_optimale_arbitrage([0.2], [1.0], [1.0], 5.0, 0.95)
    enforce = enforce_peak_constraints([6.0], 5.0, 2.0)
    snake = optimaliseer_thuisbatterij_arbitrage_snake([0.2], [1.0], [2.0], 5.0, 0.95, 5.0)
    piek_afvlakking = bereken_thuisbatterij_piekafvlakking([6.0], 5.0, 3.0, 5.0)
    opt_arb = optimaliseer_thuisbatterij_arbitrage([0.2], [1.0], [1.0], 5.0, 0.95, 5.0)
    return {
        "cap": cap,
        "tvr": tvr,
        "sim": sim,
        "ean": ean,
        "premie": premie,
        "smpc": smpc,
        "schedule": schedule,
        "peak": peak,
        "arbitrage": arbitrage,
        "enforce": enforce,
        "snake": snake,
        "piek_afvlakking": piek_afvlakking,
        "opt_arb": opt_arb
    }
