from typing import List, Dict
import z3

def verify_battery_invariants(schedule: List[Dict[str, float]], battery_spec: Dict[str, float]) -> bool:
    max_power = battery_spec.get("max_power", float("inf"))
    solver = z3.Solver()
    for step in schedule:
        soc = step["soc"]
        charge = step["charge_power"]
        discharge = step["discharge_power"]
        solver.add(soc >= 0, soc <= 100)
        solver.add(charge >= 0, charge <= max_power)
        solver.add(discharge >= 0, discharge <= max_power)
        solver.add(z3.Or(charge == 0, discharge == 0))
    return solver.check() == z3.sat
