"""
ASC-Core Integrated Application: Vlaamse Premie & Fietsvergoeding Suite
Gegenereerd & Geverifieerd door: openrouter/nvidia/nemotron-3.5-lightning:free
"""

from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
bereken_mijnverbouwpremie_warmtepomp('laag', 2000.0, True)
bereken_fietsvergoeding(10, 20, 2500.0)
def voer_suite_uit():
    return {
        'premie': bereken_mijnverbouwpremie_warmtepomp('laag', 2000.0, True),
        'fietsvergoeding': bereken_fietsvergoeding(10, 20, 2500.0)
    }
