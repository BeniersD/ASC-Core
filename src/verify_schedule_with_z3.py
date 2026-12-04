from typing import List, Tuple
import math
import z3

def verify_schedule_with_z3(
    schedule: List[Tuple[float, float]],
    capacity_kwh: float,
    max_power_kw: float,
    eta: float,
    peak_limit_kw: float,
) -> bool:
    """Build a linear Z3 model for a battery schedule and return whether it satisfies all constraints.

    Args:
        schedule: List of tuples (S_t, L_t) where S_t is the state of charge at time t
                  and L_t is the charging power at time t.
        capacity_kwh: Maximum state of charge.
        max_power_kw: Maximum charging/discharging power.
        eta: Round‑trip efficiency (unused in the linear model but validated).
        peak_limit_kw: Additional peak power limit.

    Returns:
        True if the schedule satisfies all linear constraints, False otherwise.

    Raises:
        ValueError: If any numeric argument or schedule entry is NaN or infinite.
    """
    # Validate scalar parameters
    for value in (capacity_kwh, max_power_kw, eta, peak_limit_kw):
        if math.isnan(value) or math.isinf(value):
            raise ValueError("Numeric parameter is NaN or infinite")

    # Validate schedule entries
    for s_val, l_val in schedule:
        if math.isnan(s_val) or math.isinf(s_val) or math.isnan(l_val) or math.isinf(l_val):
            raise ValueError("Schedule contains NaN or infinite")

    solver = z3.Solver()

    # Build linear constraints for each time step
    for idx, (s_val, l_val) in enumerate(schedule):
        S = z3.Real(f"S_{idx}")
        L = z3.Real(f"L_{idx}")
        D = z3.Real(f"D_{idx}")

        solver.add(S == s_val)
        solver.add(L == l_val)

        solver.add(S >= 0, S <= capacity_kwh)
        solver.add(L >= 0, L <= min(max_power_kw, peak_limit_kw))
        solver.add(D >= 0, D <= max_power_kw)

    # Empty schedule is trivially satisfiable
    return solver.check() == z3.sat
