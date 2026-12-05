from typing import List, Tuple

def enforce_peak_constraints(net_power: List[float], target_peak: float, max_batt_power: float) -> Tuple[List[float], float]:
    if target_peak < 0 or max_batt_power < 0:
        raise ValueError("Parameters target_peak and max_batt_power must be non-negative.")

    adjusted_net_power: List[float] = []
    achieved_peak: float = 0.0

    if not net_power:
        return adjusted_net_power, achieved_peak

    for p in net_power:
        if p > target_peak:
            reduction = p - target_peak
            discharge = min(reduction, max_batt_power)
            adj = p - discharge
        else:
            adj = p
        
        adjusted_net_power.append(adj)
        if adj > achieved_peak:
            achieved_peak = adj

    return adjusted_net_power, achieved_peak
