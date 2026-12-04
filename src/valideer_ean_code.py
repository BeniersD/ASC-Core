def valideer_ean_code(ean: str) -> bool:
    if not isinstance(ean, str):
        return False
    if len(ean) != 18:
        return False
    if ean[:2] != "54":
        return False
    for c in ean:
        if c not in "0123456789":
            return False
    checksum = 0
    for i, c in enumerate(ean[:17]):
        digit = ord(c) - 48
        if i % 2 == 1:
            checksum += digit
        else:
            checksum += digit * 2
    checksum %= 10
    return int(ean[17]) == checksum
