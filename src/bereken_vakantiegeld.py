def bereken_vakantiegeld(jaartal: float, is_bediende: bool, aantal_dagen: int) -> float:
    if not isinstance(jaartal, (int, float)) or jaartal <= 0:
        raise ValueError("Jaartal moet een positief getal zijn.")
    if not isinstance(aantal_dagen, int) or aantal_dagen <= 0:
        raise ValueError("Aantal dagen moet een positief geheel getal zijn.")
    if not isinstance(is_bediende, bool):
        raise ValueError("is_bediende moet een boolean zijn.")

    coefficient = aantal_dagen / 30.0

    if not is_bediende:
        resultaat = 0.1538 * (1.08 * jaartal) * coefficient
    else:
        maand_loon = jaartal / 12.0
        resultaat = 0.92 * maand_loon * coefficient

    return round(float(resultaat), 2)
