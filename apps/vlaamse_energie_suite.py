"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.valideer_ean_code import valideer_ean_code
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving

def voer_suite_uit():
    e = valideer_ean_code("541448860001234567")
    c = bereken_capaciteitstarief([3.0] * 35040, 41.50)
    t = bereken_tvr(5000.0, 3000.0, 0.6, 0.3, 0.1)
    s = simuleer_thuisbatterij_dag([1.0]*24, [2.0]*24, 5.0)
    m = bereken_mijnverbouwpremie_warmtepomp("laag", 5000.0, True)
    o = optimize_microgrid_smpc(3.0, 0.5, 5.0)
    cs = compute_optimal_schedule([0.2]*4, [1.0]*4, 5.0, 3.0, 0.95, None)
    sp = simulate_peak_shaving([(1.0, 0.0)]*4, [1.0]*4, [2.0]*4, 15)
    return {
        "ean": e,
        "capaciteitstarief": c,
        "tvr": t,
        "thuisbatterij": s,
        "premie": m,
        "smpc": o,
        "schedule": cs,
        "peak_shaving": sp
    }
