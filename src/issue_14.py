def bereken_fietsvergoeding(kilometers_enkele_reis, aantal_dagen_gewerkt, jaarlijks_plafond=2500.0):
    if kilometers_enkele_reis < 0:
        raise ValueError("kilometers_enkele_reis mag niet negatief zijn")
    if aantal_dagen_gewerkt < 0:
        raise ValueError("aantal_dagen_gewerkt mag niet negatief zijn")
    bedrag = (kilometers_enkele_reis * 2) * aantal_dagen_gewerkt * 0.35
    return min(bedrag, jaarlijks_plafond)
