"""
ASC-Core Integrated Application: Vlaamse Energie en Netbeheer Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.simulate_peak_shaving import simulate_peak_shaving
from src.enforce_peak_constraints import enforce_peak_constraints
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking

def voer_suite_uit() -> dict:
    kap = bereken_capaciteitstarief([3.0] * 35040, 41.50)
    tvr = bereken_tvr(5000.0, 4000.0, 0.6, 0.3, 0.1)
    sim = simuleer_thuisbatterij_dag([1.0]*24, [1.0]*24, 5.0)
    ean = valideer_ean_code("541448860000000010")
    premie = bereken_mijnverbouwpremie_warmtepomp("laag", 8000.0, True)
    peak = simulate_peak_shaving([(0.0, 0.0)], [2.0], [5.0], 15)
    enforce = enforce_peak_constraints([6.0, 4.0], 5.0, 2.0)
    opt = optimaliseer_thuisbatterij_arbitrage([0.2]*4, [1.0]*4, [0.5]*4, 5.0, 0.9, 0.3)
    afvlak = bereken_thuisbatterij_piekafvlakking([6.0, 3.0], 5.0, 2.0, 4.0)
    return {
        "kap": kap,
        "tvr": tvr,
        "sim": sim,
        "ean": ean,
        "premie": premie,
        "peak": peak,
        "enforce": enforce,
        "opt": opt,
        "afvlak": afvlak
    }
