def valideer_rijksregisternummer(rrn: str) -> bool:
    if not (isinstance(rrn, str) and rrn.isdigit() and len(rrn) == 11):
        return False
    first9 = rrn[:9]
    last2 = rrn[-2:]
    if int(first9[:4]) >= 2000:
        base = int('2' + first9[:4])
    else:
        base = int(first9)
    expected = 97 - (base % 97)
    return last2 == f"{expected:02d}"
