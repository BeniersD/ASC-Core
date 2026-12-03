def valideer_iban(iban: str) -> bool:
    if not isinstance(iban, str):
        return False
    cleaned = iban.replace(" ", "")
    if not cleaned.startswith("BE"):
        return False
    if len(cleaned) != 16:
        return False
    if not cleaned[2:].isdigit():
        return False
    return True
