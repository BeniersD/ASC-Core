from src.bereken_btw import bereken_btw
from src.valideer_iban import valideer_iban

def maak_factuur_overzicht(iban: str, netto_bedrag: float, btw_percentage: float = 21.0) -> dict:
    if not valideer_iban(iban):
        return {"geldig": False, "fout": "Ongeldig IBAN"}
    
    btw_bedrag = bereken_btw(netto_bedrag, btw_percentage)
    totaal = round(netto_bedrag + btw_bedrag, 2)
    
    return {
        "geldig": True,
        "iban": iban,
        "netto": netto_bedrag,
        "btw": btw_bedrag,
        "totaal": totaal
    }
