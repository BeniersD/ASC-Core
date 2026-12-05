"""
ASC-Core Integrated Application: Vlaamse Energie & Thuisbatterij Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.valideer_ean_code import valideer_ean_code

def voer_suite_uit() -> dict:
    tvr = bereken_tvr(5000.0, 3500.0, 0.6, 0.30, 0.05)
    thuisbatterij = simuleer_thuisbatterij_dag([1.0]*24, [2.0]*24, 5.0)
    capaciteitstarief = bereken_capaciteitstarief([3.0]*8760, 41.50)
    premie = bereken_mijnverbouwpremie_warmtepomp("laag", 8000.0, True)
    ean = valideer_ean_code("541448860000123456")
    return {
        "tvr": tvr,
        "thuisbatterij": thuisbatterij,
        "capaciteitstarief": capaciteitstarief,
        "premie": premie,
        "ean": ean
    }
