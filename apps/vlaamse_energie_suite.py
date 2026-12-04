"""
ASC-Core Integrated Application: Vlaamse Energie en Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving

def voer_suite_uit(kwartierpieken: list, tarief_kw: float, inv: float, jaar_opb: float, zelf_pct: float, afn_prijs: float, inj_prijs: float, verbruik: list, productie: list, cap: float, ean: str, cat: str, factuur: float, beschut: bool, p_dem: float, bat_soc: float, tarif_lim: float, prices: list, solar_fc: list, cap_kwh: float, max_p_kw: float, eta: float, peak_lim: float, schedule: list, base_load: list):
    cap_tarief = bereken_capaciteitstarief(kwartierpieken, tarief_kw)
    tvr = bereken_tvr(inv, jaar_opb, zelf_pct, afn_prijs, inj_prijs)
    thuis = simuleer_thuisbatterij_dag(verbruik, productie, cap)
    ean_val = valideer_ean_code(ean)
    premie = bereken_mijnverbouwpremie_warmtepomp(cat, factuur, beschut)
    opt_smpc = optimize_microgrid_smpc(p_dem, bat_soc, tarif_lim)
    comp_sched = compute_optimal_schedule(prices, solar_fc, cap_kwh, max_p_kw, eta, peak_lim)
    sim_peak = simulate_peak_shaving(schedule, solar_fc, base_load)
    return {
        "capaciteitstarief": cap_tarief,
        "tvr": tvr,
        "thuisbatterij": thuis,
        "ean_geldig": ean_val,
        "premie": premie,
        "smpc": opt_smpc,
        "schedule": comp_sched,
        "peak_shaving": sim_peak
    }
