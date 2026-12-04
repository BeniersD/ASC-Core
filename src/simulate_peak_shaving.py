from typing import List, Tuple

def simulate_peak_shaving(
    schedule: List[Tuple[float, float]],
    solar_forecast: List[float],
    base_load: List[float],
    interval_minutes: int = 15,
) -> Tuple[float, List[float]]:
    """
    Simuleert het totale netverbruik per interval en berekent de maximale kwartierpiek (kW)
    op basis van een schema, zonne-forecast en basislaad.

    Parameters
    ----------
    schedule : List[Tuple[float, float]]
        Lijst met tuples waarin het eerste element het netto batterijeffect (kW) is.
    solar_forecast : List[float]
        Lijst met voorspelde zonne-energie (kW) per interval.
    base_load : List[float]
        Lijst met basislaad (kW) per interval.
    interval_minutes : int, optional
        De tijdsduur per interval in minuten, standaard 15.

    Returns
    -------
    Tuple[float, List[float]]
        (max_peak_kw, net_load_series)

    Raises
    ------
    AssertionError
        Als de lengtes van de drie invoerlijsten niet exact gelijk zijn.
    """
    # Controleer gelijke lengte
    assert len(schedule) == len(solar_forecast) == len(base_load), (
        "Lijstlengtes van schedule, solar_forecast en base_load moeten exact gelijk zijn."
    )

    # Bereken net load per interval
    net_load_series: List[float] = [
        base - solar + sch[0]
        for base, solar, sch in zip(base_load, solar_forecast, schedule, strict=True)
    ]

    # Bereken maximale kwartierpiek, negatieve waarden worden naar nul gekanteld
    max_peak_kw: float = max((nl if nl > 0 else 0.0) for nl in net_load_series)

    return max_peak_kw, net_load_series
