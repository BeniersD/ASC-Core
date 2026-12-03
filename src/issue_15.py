def bereken_maaltijdcheques(aantal_cheques: int, eigen_bijdrage: float, werkgevers_bijdrage: float) -> dict:
    if not isinstance(aantal_cheques, int) or aantal_cheques < 0:
        raise ValueError("aantal_cheques moet een niet-negatief geheel getal zijn")
    if not isinstance(eigen_bijdrage, (int, float)) or eigen_bijdrage < 0:
        raise ValueError("eigen_bijdrage moet een niet-negatief getal zijn")
    if not isinstance(werkgevers_bijdrage, (int, float)) or werkgevers_bijdrage < 0:
        raise ValueError("werkgevers_bijdrage moet een niet-negatief getal zijn")
    
    max_nominale_waarde = 10.0
    if (float(eigen_bijdrage) + float(werkgevers_bijdrage)) > max_nominale_waarde:
        raise ValueError("sum of contributions exceeds maximum cheque value")
        
    werknemer_totaal = round(aantal_cheques * float(eigen_bijdrage), 2)
    werkgever_totaal = round(aantal_cheques * float(werkgevers_bijdrage), 2)
    
    return {
        "werknemer_totaal": werknemer_totaal,
        "werkgever_totaal": werkgever_totaal
    }
