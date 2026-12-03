def bereken_overuren_toeslag(uurloon: float, overuren_weekdagen: float, overuren_weekend: float) -> float:
    return round(overuren_weekdagen * overuren_weekend * uurloon, 2)
