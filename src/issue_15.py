def bereken_maaltijdcheques(aantal_cheques, eigen_bijdrage, werkgevers_bijdrage):
    if not isinstance(aantal_cheques, int) or isinstance(aantal_cheques, bool):
        raise ValueError("aantal_cheques moet een positief geheel getal zijn")
    if aantal_cheques < 0:
        raise ValueError("aantal_cheques moet een positief geheel getal zijn")
    
    if not isinstance(eigen_bijdrage, (int, float)) or isinstance(eigen_bijdrage, bool):
        raise ValueError("eigen_bijdrage moet een niet-negatieve float zijn")
    if eigen_bijdrage < 0:
        raise ValueError("eigen_bijdrage moet een niet-negatieve float zijn")
        
    if not isinstance(werkgevers_bijdrage, (int, float)) or isinstance(werkgevers_bijdrage, bool):
        raise ValueError("werkgevers_bijdrage moet een niet-negatieve float zijn")
    if werkgevers_bijdrage < 0:
        raise ValueError("werkgevers_bijdrage moet een niet-negatieve float zijn")
        
    max_nominaal = 9.0
    if eigen_bijdrage + werkgevers_bijdrage > max_nominaal:
        raise ValueError("De som van de bijdragen mag de wettelijke maximale nominale waarde niet overschrijden")
        
    werknemer_totaal = round(aantal_cheques * eigen_bijdrage, 2)
    werkgever_totaal = round(aantal_cheques * werkgevers_bijdrage, 2)
    
    return {
        "werknemer_totaal": werknemer_totaal,
        "werkgever_totaal": werkgever_totaal
    }
