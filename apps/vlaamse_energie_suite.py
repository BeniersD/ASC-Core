"""
ASC-Core Integrated Application: Vlaamse Energie en Duurzaamheidssuite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimize_microgrid_smpc import optimize_microgrid_smpc

def voer_suite_uit(kwartierpieken_kw: list, investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float, verbruik: list, productie: list, capaciteit_kwh: float, ean: str, inkomenscategorie: str, factuurbedrag_excl_btw: float, beschrijvende_afnemer: bool, power_demand: float, battery_soc: float, tariff_limit: float) -> dict:
    capaciteit = bereken_capaciteitstarief(kwartierpieken_kw)
    tvr = bereken_tvr(investering_euro, jaaropbrengst_kwh, zelfverbruik_pct, afnameprijs_kwh, injectietarief_kwh)
    thuisbatterij = simuleer_thuisbatterij_dag(verbruik, productie, capaciteit_kwh)
    ean_geldig = valideer_ean_code(ean)
    premie = bereken_mijnverbouwpremie_warmtepomp(inkomenscategorie, factuurbedrag_excl_btw, beschrijvende_afnemer)
    smpc = optimize_microgrid_smpc(power_demand, battery_soc, tariff_limit)
    return {
        "capaciteitstarief": capaciteit,
        "terugverdientijd": tvr,
        "thuisbatterij": thuisbatterij,
        "ean_geldig": ean_geldig,
        "premie": premie,
        "smpc": smpc
    }
