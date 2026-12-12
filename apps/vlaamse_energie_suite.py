"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: openrouter/openrouter/free
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp

def voer_suite_uit():
    tvr = bereken_tvr(investering_euro=5000.0, jaaropbrengst_kwh=4000.0, zelfverbruik_pct=0.6, afnameprijs_kwh=0.30, injectietarief_kwh=0.08)
    batterij = simuleer_thuisbatterij_dag(verbruik=[2.0, 1.0, 3.0], productie=[3.0, 0.0, 1.0], capaciteit_kwh=5.0)
    capaciteitstarief = bereken_capaciteitstarief(kwartierpieken_kw=[2.5, 2.5], tarief_per_kw=41.50)
    ean_geldig = valideer_ean_code(ean="54" + "0" * 15 + "4")
    premie = bereken_mijnverbouwpremie_warmtepomp(inkomenscategorie="laag", factuurbedrag_excl_btw=4000.0, beschrijvende_afnemer=False)
    return {"tvr": tvr, "batterij": batterij, "capaciteitstarief": capaciteitstarief, "ean_geldig": ean_geldig, "premie": premie}
