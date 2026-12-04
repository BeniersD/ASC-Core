def bereken_tvr(investering_euro: float, jaaropbrengst_kwh: float, zelfverbruik_pct: float, afnameprijs_kwh: float, injectietarief_kwh: float) -> float:
    zelfverbruik_kwh = jaaropbrengst_kwh * zelfverbruik_pct
    injectie_kwh = jaaropbrengst_kwh * (1.0 - zelfverbruik_pct)
    jaarlijkse_besparing = (zelfverbruik_kwh * afnameprijs_kwh) + (injectie_kwh * injectietarief_kwh)
    if jaarlijkse_besparing <= 0.0:
        return -1.0
    return round(investering_euro / jaarlijkse_besparing, 1)
