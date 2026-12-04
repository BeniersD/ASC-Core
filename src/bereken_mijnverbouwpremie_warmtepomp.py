from typing import Literal, Dict

def bereken_mijnverbouwpremie_warmtepomp(
    inkomenscategorie: Literal["laag", "midden", "hoog"],
    factuurbedrag_excl_btw: float,
    beschrijvende_afnemer: bool,
) -> float:
    """
    Bereken de Vlaamse warmtepomppremie voor een inkomenscategorie.

    Parameters
    ----------
    inkomenscategorie : Literal["laag", "midden", "hoog"]
        De inkomenscategorie van de klant.
    factuurbedrag_excl_btw : float
        Het factuurbedrag exclusief BTW. Moet strikt positief zijn.
    beschrijvende_afnemer : bool
        Indien True, wordt een toeslag van 10 % op de basispremie toegepast.

    Returns
    -------
    float
        De premie, beperkt tot het wettelijke maximumplafond voor de categorie.
    """
    # Validatie van de inkomenscategorie
    if inkomenscategorie not in ("laag", "midden", "hoog"):
        raise ValueError(
            "Inkomenscategorie moet 'laag', 'midden' of 'hoog' zijn."
        )

    # Validatie van het factuurbedrag
    if factuurbedrag_excl_btw <= 0:
        raise ValueError("Factuurbedrag_excl_btw moet positief zijn.")

    # Prijsregels per categorie
    PRICING_RULES: Dict[str, Dict[str, float]] = {
        "laag": {"percentage": 0.5, "max_plafond": 2000.0},
        "midden": {"percentage": 0.5, "max_plafond": 1100.0},
        "hoog": {"percentage": 0.4, "max_plafond": 1000.0},
    }

    rules = PRICING_RULES[inkomenscategorie]
    basispremie = rules["percentage"] * factuurbedrag_excl_btw

    if beschrijvende_afnemer:
        basispremie *= 1.1

    return min(basispremie, rules["max_plafond"])
