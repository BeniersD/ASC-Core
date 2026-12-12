def bereken_veilige_offerte(
    iban: str,
    inkoopprijs: float,
    bruto_verkoopprijs: float,
    korting_percentage: float,
    aantal_stuks: int,
) -> dict:
    from src.valideer_iban import valideer_iban
    from src.bereken_btw import bereken_btw

    if not valideer_iban(iban):
        return {"status": "REJECTED", "reden": "Ongeldig Belgisch IBAN"}

    if inkoopprijs < 0 or bruto_verkoopprijs <= 0 or aantal_stuks <= 0 or korting_percentage < 0 or korting_percentage > 100:
        return {"status": "REJECTED", "reden": "Ongeldige invoerwaarden"}

    totale_korting = korting_percentage
    if aantal_stuks >= 50:
        totale_korting += 5.0
    if totale_korting > 40.0:
        totale_korting = 40.0

    netto_eenheidsprijs = bruto_verkoopprijs * (1 - totale_korting / 100)
    marge_begrensd = False
    if netto_eenheidsprijs < inkoopprijs * 1.08:
        netto_eenheidsprijs = round(inkoopprijs * 1.08, 2)
        marge_begrensd = True

    subtotaal_excl_btw = round(netto_eenheidsprijs * aantal_stuks, 2)
    btw_bedrag = bereken_btw(subtotaal_excl_btw, 21.0)
    totaal_incl_btw = round(subtotaal_excl_btw + btw_bedrag, 2)

    return {
        "status": "APPROVED",
        "iban": iban.replace(" ", ""),
        "aantal": aantal_stuks,
        "netto_eenheidsprijs": netto_eenheidsprijs,
        "subtotaal_excl_btw": subtotaal_excl_btw,
        "btw": btw_bedrag,
        "totaal_incl_btw": totaal_incl_btw,
        "marge_begrensd": marge_begrensd
    }
