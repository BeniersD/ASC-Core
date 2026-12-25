"""
ASC-Core Integrated Application: Vlaamse Energie en Thuisbatterij Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking

def voer_suite_uit(kwartierpieken_kw: list, investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, inkomenscategorie: str, factuurbedrag_excl_btw: float, beschrijvende_afnemer: bool, net_load_profile: list, max_capacity_kwh: float, max_power_kw: float, target_peak_kw: float) -> dict:
    cap_tarief = bereken_capaciteitstarief(kwartierpieken_kw)
    tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    batterij_dag = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    premie = bereken_mijnverbouwpremie_warmtepomp(inkomenscategorie, factuurbedrag_excl_btw, beschrijvende_afnemer)
    piekafvlakking = bereken_thuisbatterij_piekafvlakking(net_load_profile, max_capacity_kwh, max_power_kw, target_peak_kw)
    return {
        "capaciteitstarief": cap_tarief,
        "tvr": tvr,
        "batterij_dag": batterij_dag,
        "premie": premie,
        "piekafvlakking": piekafvlakking
    }
