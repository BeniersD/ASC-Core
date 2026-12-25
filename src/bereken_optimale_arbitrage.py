from typing import Dict, List


def bereken_optimale_arbitrage(
    prices: List[float],
    pv: List[float],
    load: List[float],
    capacity: float,
    rte: float
) -> List[Dict[str, float]]:
    assert len(prices) == len(pv) == len(load), "Lengtes van prices, pv en load moeten overeenkomen"
    n = len(prices)
    if n == 0:
        return []
    avg_price = sum(prices) / n
    soc = 0.0
    result: List[Dict[str, float]] = []
    for i in range(n):
        net_load = load[i] - pv[i]
        charge = 0.0
        discharge = 0.0
        if net_load > 0:
            if prices[i] < avg_price:
                charge = min(net_load, capacity - soc)
                soc += charge
            else:
                discharge = min(net_load, soc * rte)
                soc -= discharge / rte
        else:
            surplus = -net_load
            if prices[i] < avg_price:
                charge = min(surplus, capacity - soc)
                soc += charge
            else:
                discharge = min(surplus, soc * rte)
                soc -= discharge / rte
        soc = max(0.0, min(capacity, soc))
        result.append({"charge": round(charge, 6), "discharge": round(discharge, 6)})
    return result

