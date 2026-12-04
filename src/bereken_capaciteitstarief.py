from typing import List


def bereken_capaciteitstarief(
    kwartierpieken_kw: List[float],
    tarief_per_kw: float = 41.50,
) -> float:
    kwartieren_per_maand = 35040 // 12
    maandpieken = [0.0] * 12
    for index, piek in enumerate(kwartierpieken_kw):
        maand = index // kwartieren_per_maand
        if maand >= 12:
            break
        if piek > maandpieken[maand]:
            maandpieken[maand] = piek
    for maand in range(12):
        if maandpieken[maand] < 2.5:
            maandpieken[maand] = 2.5
    gemiddelde_piek = sum(maandpieken) / 12.0
    return float(gemiddelde_piek * tarief_per_kw)
