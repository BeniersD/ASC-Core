from typing import List, Dict

def simuleer_thuisbatterij_dag(
    verbruik: List[float],
    productie: List[float],
    capaciteit_kwh: float,
) -> Dict[str, float]:
    """
    Simuleer een dag (max. 24 uur) met gegeven verbruik en productie.
    Retourneert een dict met totale zelfverbruik, netafname en netinjectie.
    """
    if capaciteit_kwh < 0:
        raise ValueError("Capaciteit moet niet-negatief zijn")
    soc: float = 0.0  # state of charge in kWh
    totale_netafname: float = 0.0
    totale_netinjectie: float = 0.0
    totale_verbruik: float = 0.0

    for v, p in zip(verbruik, productie, strict=True):
        totale_verbruik += v

        # Direct self-consumption
        direct = min(v, p)
        resterend_verbruik = v - direct
        resterende_productie = p - direct

        # Battery discharge to cover remaining consumption
        discharge = min(resterend_verbruik, soc)
        soc -= discharge
        resterend_verbruik -= discharge

        # Any remaining consumption must be taken from the grid
        totale_netafname += resterend_verbruik

        # Battery charge with remaining production
        charge = min(resterende_productie, capaciteit_kwh - soc)
        soc += charge
        resterende_productie -= charge

        # Any leftover production is injected into the grid
        totale_netinjectie += resterende_productie

    totaal_zelfverbruik = totale_verbruik - totale_netafname

    return {
        "totaal_zelfverbruik": totaal_zelfverbruik,
        "totale_netafname": totale_netafname,
        "totale_netinjectie": totale_netinjectie,
    }
