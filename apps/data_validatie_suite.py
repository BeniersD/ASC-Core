"""
ASC-Core Integrated Application: Data Validatie en Identificatie Suite
Gegenereerd & Geverifieerd door: google/gemini-3.5-flash-lite
"""

from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.valideer_iban import valideer_iban
from src.valideer_ean_code import valideer_ean_code

def voer_suite_uit(rrn: str, iban: str, ean: str) -> dict:
    is_rrn = valideer_rijksregisternummer(rrn)
    is_iban = valideer_iban(iban)
    is_ean = valideer_ean_code(ean)
    return {
        "geldig_rrn": is_rrn,
        "geldig_iban": is_iban,
        "geldig_ean": is_ean
    }
