"""
ASC-Core Integrated Application: Vlaamse Energie & Zonnepanelen Suite
Gegenereerd & Geverifieerd door: openrouter/nvidia/nemotron-3.5-lightning:free
"""

from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
bereken_tvr(10000.0, 3000.0, 0.6, 0.2, 0.05)
simuleer_thuisbatterij_dag([1.0, 2.0], [3.0, 1.0], 5.0)
def voer_suite_uit():
    return {
        'tvr': bereken_tvr(10000.0, 3000.0, 0.6, 0.2, 0.05),
        'batterij': simuleer_thuisbatterij_dag([1.0, 2.0], [3.0, 1.0], 5.0)
    }
