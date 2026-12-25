from typing import Dict, List

def optimaliseer_thuisbatterij_arbitrage(
    prices: List[float],
    pv: List[float],
    load: List[float],
    capacity: float,
    rte: float,
    peak_limit: float
) -> List[Dict[str, float]]:
    if not prices or not pv or not load or len(prices) != len(pv) or len(prices) != len(load):
        return []
    
    if capacity <= 0 or rte <= 0 or rte > 1:
        return []
        
    result: List[Dict[str, float]] = []
    soc: float = 0.0
    
    for i in range(len(prices)):
        charge: float = 0.0
        discharge: float = 0.0
        
        surplus: float = pv[i] - load[i]
        
        if surplus > 0:
            max_charge: float = min(surplus, (capacity - soc) / rte)
            if max_charge > 0:
                charge = max_charge
                soc += charge * rte
        elif prices[i] > peak_limit:
            max_discharge: float = min(-surplus, soc * rte)
            if max_discharge > 0:
                discharge = max_discharge
                soc -= discharge / rte
                
        if soc < 0:
            soc = 0.0
        elif soc > capacity:
            soc = capacity
            
        result.append({
            "charge": charge,
            "discharge": discharge,
            "soc": soc
        })
        
    return result


