from typing import List, Dict

def bereken_optimale_arbitrage(prices: List[float], pv: List[float], load: List[float], capacity: float, rte: float) -> List[Dict[str, float]]:
    assert len(prices) == len(pv) == len(load), "Input lists must have the same length"
    n = len(prices)
    if n == 0:
        return []
    
    benchmark = sum(prices) / n
    soc = 0.0
    result: List[Dict[str, float]] = []
    
    for i in range(n):
        charge = 0.0
        discharge = 0.0
        
        if prices[i] < benchmark and soc < capacity:
            charge = min(capacity - soc, load[i])
        
        if prices[i] >= benchmark and soc > 0:
            discharge = soc * rte
        
        soc = soc + charge - discharge / rte
        if soc < 0:
            soc = 0.0
        if soc > capacity:
            soc = float(capacity)
        
        result.append({'charge': charge, 'discharge': discharge})
    
    return result

