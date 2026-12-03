def bereken_btw(bedrag: float, percentage: float = 21.0) -> float:
    if bedrag <= 0:
        return 0.0
    return round((bedrag * percentage) / 100, 2)
