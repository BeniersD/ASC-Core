import math
from typing import List, Tuple

def bereken_thuisbatterij_piekafvlakking(
    net_load_profile: List[float],
    max_capacity_kwh: float,
    max_power_kw: float,
    target_peak_kw: float
) -> Tuple[float, List[float]]:
    if not net_load_profile:
        return 0.0, []

    for val in net_load_profile:
        if not math.isfinite(val):
            raise ValueError("Invalid value in net_load_profile")

    if not (math.isfinite(max_capacity_kwh) and math.isfinite(max_power_kw) and math.isfinite(target_peak_kw)):
        raise ValueError("Invalid parameters")

    soc = max_capacity_kwh
    adjusted_profile: List[float] = []
    max_peak = 0.0

    for load in net_load_profile:
        current_load = load
        if load > target_peak_kw and max_capacity_kwh > 0.0:
            excess = load - target_peak_kw
            power_to_use = min(excess, max_power_kw)
            energy_needed = power_to_use * 0.25
            
            if soc >= energy_needed:
                soc -= energy_needed
                current_load = load - power_to_use
            else:
                power_from_soc = soc / 0.25
                soc = 0.0
                current_load = load - power_from_soc

        adjusted_profile.append(current_load)
        if current_load > max_peak:
            max_peak = current_load

    return max_peak, adjusted_profile
