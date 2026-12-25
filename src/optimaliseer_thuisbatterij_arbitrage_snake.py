from typing import Dict, List


def optimaliseer_thuisbatterij_arbitrage_snake(
    prijzen: List[float],
    verbruik: List[float],
    opwek: List[float],
    capacity_kwh: float,
    rte: float,
    peak_limit_kw: float,
) -> List[Dict[str, float]]:
    if not (len(prijzen) == len(verbruik) == len(opwek) and len(prijzen) >= 1):
        raise AssertionError("Invoerlijsten moeten dezelfde lengte hebben en minstens 1 element bevatten.")
    if not (0.0 < rte <= 1.0):
        raise AssertionError("RTE moet in (0, 1] liggen.")
    if capacity_kwh < 0.0:
        raise AssertionError("capacity_kwh moet >= 0 zijn.")
    if peak_limit_kw <= 0.0:
        raise AssertionError("peak_limit_kw moet > 0 zijn.")

    resultaten: List[Dict[str, float]] = []

    for _prijs, verbruik_kw, opwek_kw in zip(prijzen, verbruik, opwek, strict=True):
        netto_kw = opwek_kw - verbruik_kw
        laad_kw = 0.0
        ontlaad_kw = 0.0

        if netto_kw < 0.0:
            laad_kw = min(peak_limit_kw, -netto_kw)
        elif netto_kw > 0.0:
            ontlaad_kw = min(peak_limit_kw, netto_kw)

        resultaten.append({
            "charge_kw": float(laad_kw),
            "discharge_kw": float(ontlaad_kw),
        })

    return resultaten

