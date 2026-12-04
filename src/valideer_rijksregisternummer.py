def valideer_rijksregisternummer(rrn: str) -> bool:
    if not isinstance(rrn, str) or len(rrn) != 11 or not rrn.isdigit():
        return False
    first9 = int(rrn[:9])
    last2 = int(rrn[9:])
    if last2 == 97 - (first9 % 97):
        return True
    if last2 == 97 - ((first9 + 2000000000) % 97):
        return True
    return False
