"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.simulate_peak_shaving import simulate_peak_shaving
from src.bereken_optimale_arbitrage import bereken_optimale_arbitrage
from src.enforce_peak_constraints import enforce_peak_constraints
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking

def voer_suite_uit(investering: float, jaaropbrengst: float, zelfverbruik_pct: float, afnameprijs: float, injectietarief: float, verbruik_dag: list, productie_dag: list, capaciteit: float, kwartierpieken: list, tarief_kw: float, ean: str, inkomenscategorie: str, factuurbedrag: float, beschrijvende_afnemer: bool, power_demand: float, battery_soc: float, tariff_limit: float, schedule: list, base_load: list, prices: list, pv: list, load: list, rte: float, net_power: list, target_peak: float, max_batt_power: float, net_load_profile: list, max_capacity_kwh: float, max_power_kw: float, target_peak_kw: float) -> dict:
    res_tvr = bereken_tvr(investering, jaaropbrengst, zelfverbruik_pct, afnameprijs, injectietarief)
    res_sim = simuleer_thuisbatterij_dag(verbruik_dag, productie_dag, capaciteit)
    res_cap = bereken_capaciteitstarief(kwartierpieken, tarief_kw)
    res_ean = valideer_ean_code(ean)
    res_premie = bereken_mijnverbouwpremie_warmtepomp(inkomenscategorie, factuurbedrag, beschrijvende_afnemer)
    res_smpc = optimize_microgrid_smpc(power_demand, battery_soc, tariff_limit)
    res_peak, net_load_series = simulate_peak_shaving(schedule, productie_dag, base_load, 15)
    res_arb = bereken_optimale_arbitrage(prices, pv, load, capaciteit, rte)
    res_enf_net, res_enf_peak = enforce_peak_constraints(net_power, target_peak, max_batt_power)
    res_afvlak_peak, res_afvlak_prof = bereken_thuisbatterij_piekafvlakking(net_load_profile, max_capacity_kwh, max_power_kw, target_peak_kw)
    return {
        "tvr": res_tvr,
        "sim_thuisbatterij": res_sim,
        "capaciteitstarief": res_cap,
        "ean_geldig": res_ean,
        "mijnverbouwpremie": res_premie,
        "smpc": res_smpc,
        "simulate_peak_shaving": (res_peak, net_load_series),
        "optimale_arbitrage": res_arb,
        "enforce_peak": (res_enf_net, res_enf_peak),
        "piekafvlakking": (res_afvlak_peak, res_afvlak_prof)
    }
