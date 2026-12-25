"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code

def voer_suite_uit():
    capaciteit = bereken_capaciteitstarief([3.0] * 35040, 41.50)
    premie = bereken_mijnverbouwpremie_warmtepomp("laag", 5000.0, True)
    tvr = bereken_tvr(5000.0, 4000.0, 0.6, 0.30, 0.10)
    batterij = simuleer_thuisbatterij_dag([1.0]*24, [1.0]*24, 5.0)
    ean = valideer_ean_code("541448860001234563")
    return {
        "capaciteit": capaciteit,
        "premie": premie,
        "tvr": tvr,
        "batterij": batterij,
        "ean": ean
    }
