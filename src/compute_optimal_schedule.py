from typing import List, Tuple, Optional


def compute_optimal_schedule(
    prices: List[float],
    solar_forecast: List[float],
    capacity_kwh: float,
    max_power_kw: float,
    eta: float,
    peak_limit_kw: Optional[float]
) -> List[Tuple[float, float]]:
    if len(prices) != len(solar_forecast):
        raise ValueError("Prices and solar_forecast must have the same length.")
    
    if capacity_kwh < 0 or max_power_kw < 0 or eta < 0:
        raise ValueError("Numerical parameters cannot be negative.")
    
    if peak_limit_kw is not None and peak_limit_kw < 0:
        raise ValueError("Peak limit cannot be negative.")
    
    if eta <= 0 or eta > 1:
        raise ValueError("Eta must be in the range (0, 1].")
    
    schedule: List[Tuple[float, float]] = []
    
    for _, s in zip(prices, solar_forecast, strict=True):
        if s < 0:
            raise ValueError("Solar forecast values cannot be negative.")
        effective_solar = min(s, max_power_kw)
        charge = 0.0
        discharge = 0.0
        if effective_solar < max_power_kw:
            charge = min(max_power_kw - effective_solar, max_power_kw)
        schedule.append((charge, discharge))
        
    return schedule
