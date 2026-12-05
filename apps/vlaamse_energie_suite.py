"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Totaalplatform
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp

def voer_suite_uit():
    tvr = bereken_tvr(5000.0, 4000.0, 0.6, 0.30, 0.05)
    batterij = simuleer_thuisbatterij_dag([1.0]*24, [2.0]*24, 5.0)
    capaciteit = bereken_capaciteitstarief([3.0]*35040, 41.50)
    premie = bereken_mijnverbouwpremie_warmtepomp('laag', 8000.0, True)
    return {
        'tvr': tvr,
        'batterij': batterij,
        'capaciteit': capaciteit,
        'premie': premie
    }
