def bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt, jaarlijks_plafond=2500.0):
    if kilometers_enkele_reis < 0:
        raise ValueError("kilometers_enkele_reis cannot be negative")
    if aantal_dagen_gewerkt < 0:
        raise ValueError("aantal_dagen_gewerkt cannot be negative")
    bedrag = kilometers_enkele_reis * 2 * aantal_dagen_gewerkt * 0.35
    if bedrag > jaarlijks_plafond:
        return jaarlijks_plafond
    return bedrag
