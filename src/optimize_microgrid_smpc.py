from typing import Final

BATTERY_MIN_SOC: Final[float] = 0.0
BATTERY_MAX_SOC: Final[float] = 1.0

def optimize_microgrid_smpc(power_demand: float, battery_soc: float, tariff_limit: float) -> float:
    if battery_soc < BATTERY_MIN_SOC or battery_soc > BATTERY_MAX_SOC:
        return 0.0
    
    if tariff_limit <= 0.0:
        return 0.0

    if power_demand < 0.0:
        return 0.0

    effective_demand = float(power_demand)
    effective_tariff = float(tariff_limit)

    if battery_soc == 0.0 and effective_demand == 0.0:
        return 0.0

    optimal_power = min(effective_demand, effective_tariff)
    return float(max(0.0, optimal_power))
