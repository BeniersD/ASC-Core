from typing import List, Tuple
import math

def bereken_thuisbatterij_piekafvlakking(
    net_load_profile: List[float],
    max_capacity_kwh: float,
    max_power_kw: float,
    target_peak_kw: float
) -> Tuple[float, List[float]]:
    for val in net_load_profile:
        if not math.isfinite(val):
            raise ValueError("net_load_profile contains non-finite values")
    if not math.isfinite(max_capacity_kwh) or not math.isfinite(max_power_kw) or not math.isfinite(target_peak_kw):
        raise ValueError("Parameters contain non-finite values")
    if not net_load_profile:
        return (0.0, [])
    interval_h = 0.25
    remaining_capacity = max_capacity_kwh
    adjusted_profile: List[float] = []
    resulting_peak: float = 0.0
    for net_load in net_load_profile:
        if net_load <= target_peak_kw:
            discharge = 0.0
        else:
            max_discharge_by_power = min(max_power_kw, target_peak_kw, net_load)
            max_energy_allowed = remaining_capacity / interval_h
            discharge = min(max_discharge_by_power, max_energy_allowed)
        adjusted = net_load - discharge
        if adjusted < 0:
            adjusted = 0.0
        remaining_capacity -= discharge * interval_h
        if adjusted > resulting_peak:
            resulting_peak = adjusted
        adjusted_profile.append(adjusted)
    return (resulting_peak, adjusted_profile)
