def valideer_rijksregisternummer(rrn: str) -> bool:
    if not isinstance(rrn, str) or len(rrn) != 11 or not rrn.isdigit():
        return False

    basis = int(rrn[:9])
    controle = int(rrn[9:])

    checksum1 = 97 - (basis % 97)
    if checksum1 == controle:
        return True

    checksum2 = 97 - ((basis + 2000000000) % 97)
    if checksum2 == controle:
        return True

    return False
