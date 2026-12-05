"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.simulate_peak_shaving import simulate_peak_shaving

def voer_suite_uit() -> dict:
    kap = bereken_capaciteitstarief([3.0] * 35040, 41.50)
    tvr = bereken_tvr(5000.0, 4000.0, 0.6, 0.3, 0.1)
    batterij = simuleer_thuisbatterij_dag([1.0]*24, [2.0]*24, 5.0)
    ean = valideer_ean_code("541448860000000010")
    premie = bereken_mijnverbouwpremie_warmtepomp("laag", 4000.0, False)
    smpc = optimize_microgrid_smpc(3.0, 0.5, 5.0)
    peak = simulate_peak_shaving([(0.0, 0.0)], [1.0], [3.0], 15)
    return {
        "kap": kap,
        "tvr": tvr,
        "batterij": batterij,
        "ean": ean,
        "premie": premie,
        "smpc": smpc,
        "peak": peak
    }
