"""
ASC-Core Integrated Application: Belgische Identiteits- & Voordeelen Suite
Gegenereerd & Geverifieerd door: openrouter/nvidia/nemotron-3.5-lightning:free
"""

from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.valideer_iban import valideer_iban
from src.valideer_ean_code import valideer_ean_code
valideer_rijksregisternummer('12345678901')
valideer_iban('BE12345678901234')
valideer_ean_code('540000000000000000')
def voer_suite_uit():
    return {
        'rrn': valideer_rijksregisternummer('12345678901'),
        'iban': valideer_iban('BE12345678901234'),
        'ean': valideer_ean_code('540000000000000000')
    }
