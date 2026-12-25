"""
ASC-Core Integrated Application: Installatie en EAN Validatie Suite
Gegenereerd & Geverifieerd door: gemini/gemini-3.5-flash-lite
"""

from src.valideer_ean_code import valideer_ean_code

def voer_suite_uit(ean: str) -> dict:
    geldig = valideer_ean_code(ean)
    return {
        "ean_geldig": geldig
    }
