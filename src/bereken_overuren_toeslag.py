def bereken_overuren_toeslag(uurloon: float, overuren_weekdagen: float, overuren_weekend: float) -> float:
    weekdag_toeslag = overuren_weekdagen * uurloon * 0.50
    weekend_toeslag = overuren_weekend * uurloon * 1.00
    totaal = weekdag_toeslag + weekend_toeslag
    return round(totaal, 2)

