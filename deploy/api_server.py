"""
ASC-Core Autonomous Cloud REST API (FastAPI + OpenAPI)
Automatisch gegenereerd vanuit formeel geverifieerde modules in src/
"""
import os
import sys
from fastapi import FastAPI, Body, HTTPException

sys.path.insert(0, os.getcwd())
from src.bereken_btw import bereken_btw
from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.bereken_belastbaar_loon import bereken_belastbaar_loon
from src.bereken_vakantiegeld import bereken_vakantiegeld
from src.bereken_fietsvergoeding import bereken_fietsvergoeding
from src.bereken_maaltijdcheques import bereken_maaltijdcheques
from src.bereken_overuren_toeslag import bereken_overuren_toeslag
from src.valideer_rijksregisternummer import valideer_rijksregisternummer
from src.valideer_iban import valideer_iban
from src.maak_factuur_overzicht import maak_factuur_overzicht
from src.bereken_capaciteitstarief import bereken_capaciteitstarief
from src.bereken_tvr import bereken_tvr
from src.simuleer_thuisbatterij_dag import simuleer_thuisbatterij_dag
from src.valideer_ean_code import valideer_ean_code
from src.bereken_mijnverbouwpremie_warmtepomp import bereken_mijnverbouwpremie_warmtepomp
from src.optimize_microgrid_smpc import optimize_microgrid_smpc
from src.compute_optimal_schedule import compute_optimal_schedule
from src.simulate_peak_shaving import simulate_peak_shaving
from src.verify_schedule_with_z3 import verify_schedule_with_z3
from src.bereken_optimale_arbitrage import bereken_optimale_arbitrage
from src.enforce_peak_constraints import enforce_peak_constraints
from src.bereken_veilige_offerte import bereken_veilige_offerte
from src.verify_battery_invariants import verify_battery_invariants
from src.optimaliseer_thuisbatterij_arbitrage_snake import optimaliseer_thuisbatterij_arbitrage_snake
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking
from src.optimaliseer_thuisbatterij_arbitrage import optimaliseer_thuisbatterij_arbitrage
from src.bereken_thuisbatterij_piekafvlakking import bereken_thuisbatterij_piekafvlakking
from src.veilige_deling import veilige_deling

app = FastAPI(
    title="ASC-Core Autonomous Software Company API",
    description="Formeel geverifieerde (Z3 + Bandit + Big-O + Chaos QA) reken- en bedrijfsmodules.",
    version="2.0.0"
)

@app.get("/health")
def health_check():
    return {"status": "healthy", "active_endpoints": 28}


@app.post("/api/v1/bereken_btw", summary="bereken_btw")
def endpoint_bereken_btw(payload: dict = Body(...)):
    """Bereken het BTW-bedrag op basis van een gegeven bedrag en percentage (standaard 21.0) en rond het resultaat af op 2 decimalen. Retourneer 0.0 als het bedrag kleiner of gelijk is aan 0."""
    try:
        res = bereken_btw(**payload)
        return {"status": "ok", "function": "bereken_btw", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/valideer_rijksregisternummer", summary="valideer_rijksregisternummer")
def endpoint_valideer_rijksregisternummer(payload: dict = Body(...)):
    """Valideer een Belgisch rijksregisternummer (RRN) door te controleren of het bestaat uit exact 11 cijfers en of het controlegetal (laatste 2 cijfers) overeenkomt met 97 - (het eerste 9‑cijferige deel modulo 97), of in het geval van personen geboren vanaf 2000, 97 - ((het eerste 9‑cijferige deel + 2000000000) modulo 97). Retourneer True als geldig, anders False."""
    try:
        res = valideer_rijksregisternummer(**payload)
        return {"status": "ok", "function": "valideer_rijksregisternummer", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_belastbaar_loon", summary="bereken_belastbaar_loon")
def endpoint_bereken_belastbaar_loon(payload: dict = Body(...)):
    """Bereken het belastbaar loon door de wettelijke RSZ-aftrek van 13.07% af te trekken van het brutoloon en het resultaat af te ronden op 2 decimalen."""
    try:
        res = bereken_belastbaar_loon(**payload)
        return {"status": "ok", "function": "bereken_belastbaar_loon", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_vakantiegeld", summary="bereken_vakantiegeld")
def endpoint_bereken_vakantiegeld(payload: dict = Body(...)):
    """Bereken het vakantiegeld voor arbeiders of bedienden op basis van jaarloon, werknemertype en aantal dagen, met type-hints (jaarloon: float, is_bediende: bool, aantal_dagen: int) -> float."""
    try:
        res = bereken_vakantiegeld(**payload)
        return {"status": "ok", "function": "bereken_vakantiegeld", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_fietsvergoeding", summary="bereken_fietsvergoeding")
def endpoint_bereken_fietsvergoeding(payload: dict = Body(...)):
    """Berekent de netto fietsvergoeding op basis van kilometers per enkele reis, aantal gewerkte dagen en een jaarlijks plafond. De vergoeding is 0.35 euro per kilometer voor de heen-en-terug reis per dag. Retourneert een float."""
    try:
        res = bereken_fietsvergoeding(**payload)
        return {"status": "ok", "function": "bereken_fietsvergoeding", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_maaltijdcheques", summary="bereken_maaltijdcheques")
def endpoint_bereken_maaltijdcheques(payload: dict = Body(...)):
    """Berekent de totale inhouding voor de werknemer en de totale kost voor de werkgever voor een gegeven aantal maaltijdcheques, met validatie van de wettelijke Belgische maxima voor de bijdragen."""
    try:
        res = bereken_maaltijdcheques(**payload)
        return {"status": "ok", "function": "bereken_maaltijdcheques", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_overuren_toeslag", summary="bereken_overuren_toeslag")
def endpoint_bereken_overuren_toeslag(payload: dict = Body(...)):
    """Berekent de totale bruto toeslag voor overuren waarbij weekdagentoestanden 50% extra en weekendtoestanden 100% extra worden vergoed, gebaseerd op het uurloon. Retourneert het resultaat afgerond op 2 decimalen."""
    try:
        res = bereken_overuren_toeslag(**payload)
        return {"status": "ok", "function": "bereken_overuren_toeslag", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/valideer_rijksregisternummer", summary="valideer_rijksregisternummer")
def endpoint_valideer_rijksregisternummer(payload: dict = Body(...)):
    """Schrijf een Python functie 'valideer_rijksregisternummer(rrn: str) -> bool' die True retourneert als 'rrn' een geldig Belgisch rijksregisternummer is volgens de modulo-97 controlesom, en anders False."""
    try:
        res = valideer_rijksregisternummer(**payload)
        return {"status": "ok", "function": "valideer_rijksregisternummer", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/valideer_iban", summary="valideer_iban")
def endpoint_valideer_iban(payload: dict = Body(...)):
    """Valideer een Belgische IBAN door eerst alle witruimte te verwijderen, te controleren of de string begint met 'BE', en te verifiëren dat de totale lengte exact 16 tekens is waarbij de laatste 14 tekens cijfers zijn."""
    try:
        res = valideer_iban(**payload)
        return {"status": "ok", "function": "valideer_iban", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/maak_factuur_overzicht", summary="maak_factuur_overzicht")
def endpoint_maak_factuur_overzicht(payload: dict = Body(...)):
    """Valideer een IBAN en bereken het factuuroverzicht (netto, btw, totaal) op basis van het netto bedrag en het BTW-percentage."""
    try:
        res = maak_factuur_overzicht(**payload)
        return {"status": "ok", "function": "maak_factuur_overzicht", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_capaciteitstarief", summary="bereken_capaciteitstarief")
def endpoint_bereken_capaciteitstarief(payload: dict = Body(...)):
    """Berekent het jaarlijkse capaciteitstarief op basis van een lijst van kwartierpieken in kW en een tarief per kW, volgens de VREG-regels (gemiddelde van de 12 hoogste maandpieken met een minimum van 2.5 kW per maand)."""
    try:
        res = bereken_capaciteitstarief(**payload)
        return {"status": "ok", "function": "bereken_capaciteitstarief", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_tvr", summary="bereken_tvr")
def endpoint_bereken_tvr(payload: dict = Body(...)):
    """Bereken de terugverdientijd in jaren van een zonnepaneleninstallatie. De functie neemt de investering in euro, jaarlijkse opbrengst in kWh, zelfverbruikpercentage als breuk (0.6 = 60%), afnameprijs per kWh en injectietarief per kWh. Bereken zelfverbruik_kwh = jaaropbrengst_kwh * zelfverbruik_pct en injectie_kwh = jaaropbrengst_kwh * (1.0 - zelfverbruik_pct). Bereken de jaarlijkse besparing als (zelfverbruik_kwh * afnameprijs_kwh) + (injectie_kwh * injectietarief_kwh). Als de jaarlijkse besparing <= 0.0 is, retourneer -1.0. Anders retourneer investering_euro / jaarlijkse_besparing, afgerond op één decimaal."""
    try:
        res = bereken_tvr(**payload)
        return {"status": "ok", "function": "bereken_tvr", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/simuleer_thuisbatterij_dag", summary="simuleer_thuisbatterij_dag")
def endpoint_simuleer_thuisbatterij_dag(payload: dict = Body(...)):
    """Simuleer 24 uur in O(n) tijd waarbij overmatige zonneproductie de batterij oplaadt en tekorten worden aangevuld vanuit de batterij, en retourneer een dictionary met totale zelfverbruik, netafname en netinjectie in kWh."""
    try:
        res = simuleer_thuisbatterij_dag(**payload)
        return {"status": "ok", "function": "simuleer_thuisbatterij_dag", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/valideer_ean_code", summary="valideer_ean_code")
def endpoint_valideer_ean_code(payload: dict = Body(...)):
    """Valideert of een string een geldige 18-cijferige Belgische energie-EAN-code is die begint met '54' en voldoet aan het officiële GS1 modulo-10 controlegetal. Type hints: ean: str -> bool"""
    try:
        res = valideer_ean_code(**payload)
        return {"status": "ok", "function": "valideer_ean_code", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_mijnverbouwpremie_warmtepomp", summary="bereken_mijnverbouwpremie_warmtepomp")
def endpoint_bereken_mijnverbouwpremie_warmtepomp(payload: dict = Body(...)):
    """Bereken de Vlaamse warmtepomppremie voor inkomenscategorie 'laag', 'midden' of 'hoog' inclusief wettelijke maximumplafonds en eventuele toeslagen voor beschermde afnemers. Functie accepteert inkomenscategorie (str), factuurbedrag_excl_btw (float), beschrijvende_afnemer (bool) en retourneert premie (float)."""
    try:
        res = bereken_mijnverbouwpremie_warmtepomp(**payload)
        return {"status": "ok", "function": "bereken_mijnverbouwpremie_warmtepomp", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/optimize_microgrid_smpc", summary="optimize_microgrid_smpc")
def endpoint_optimize_microgrid_smpc(payload: dict = Body(...)):
    """Write a publication-grade function 'optimize_microgrid_smpc(power_demand: float, battery_soc: float, tariff_limit: float) -> float' that computes optimal residential battery and heat-pump scheduling under capacity-based tariffs with O(n) complexity and type hints."""
    try:
        res = optimize_microgrid_smpc(**payload)
        return {"status": "ok", "function": "optimize_microgrid_smpc", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/compute_optimal_schedule", summary="compute_optimal_schedule")
def endpoint_compute_optimal_schedule(payload: dict = Body(...)):
    """Implementeer een functie compute_optimal_schedule(prices: List[float], solar_forecast: List[float], capacity_kwh: float, max_power_kw: float, eta: float, peak_limit_kw: Optional[float]) -> List[Tuple[float, float]] die per 15‑min interval (len = N) een tuple (charge_power_kw, discharge_power_kw) teruggeeft. De functie valideert invoerlengtes, niet‑negativiteit, eta∈(0,1], behandelt een None‑peak‑limit als onbeperkt, clipt solar_forecast op max_power_kw en voert een greedy arbitrage‑ en peak‑shaving‑algoritme uit met behoud van een geldige state‑of‑charge."""
    try:
        res = compute_optimal_schedule(**payload)
        return {"status": "ok", "function": "compute_optimal_schedule", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/simulate_peak_shaving", summary="simulate_peak_shaving")
def endpoint_simulate_peak_shaving(payload: dict = Body(...)):
    """Simuleert het totale netverbruik per interval en berekent de maximale kwartierpiek (kW) op basis van een schema, zonne-forecast en basislaad. Retourneert (max_peak_kw, net_load_series). Negatieve vermogens worden gekanteld naar nul; ongelijke lijstlengtes veroorzaken een AssertionError."""
    try:
        res = simulate_peak_shaving(**payload)
        return {"status": "ok", "function": "simulate_peak_shaving", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/verify_schedule_with_z3", summary="verify_schedule_with_z3")
def endpoint_verify_schedule_with_z3(payload: dict = Body(...)):
    """Bouwt een Z3-model met variabelen S_t, L_t, D_t op basis van schedule: List[Tuple[float, float]], capacity_kwh: float, max_power_kw: float, eta: float, peak_limit_kw: float en retourneert True als het schema voldoet aan alle lineaire reële constraints, anders False. Raise ValueError bij NaN of oneindige waarden."""
    try:
        res = verify_schedule_with_z3(**payload)
        return {"status": "ok", "function": "verify_schedule_with_z3", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_optimale_arbitrage", summary="bereken_optimale_arbitrage")
def endpoint_bereken_optimale_arbitrage(payload: dict = Body(...)):
    """Berekent in O(n) tijd de optimale laad- en ontlaadprofielen over n kwartieren op basis van EPEX-prijzen, zonneproductie en laadverliezen met type‑hints (prices: List[float], pv: List[float], load: List[float], capacity: float, rte: float) -> List[Dict[str, float]]."""
    try:
        res = bereken_optimale_arbitrage(**payload)
        return {"status": "ok", "function": "bereken_optimale_arbitrage", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/enforce_peak_constraints", summary="enforce_peak_constraints")
def endpoint_enforce_peak_constraints(payload: dict = Body(...)):
    """Enforceert dynamische piekbeperkingen op een netvermogensprofiel door batterijontlading in te zetten tot een maximumvermogen, zo dat de resulterende piek zo veel mogelijk naar de doelpiek wordt gedrukt. Retourneert het aangepaste profiel en de effectief bereikte piek. Type-hints: (net_power: List[float], target_peak: float, max_batt_power: float) -> Tuple[List[float], float]"""
    try:
        res = enforce_peak_constraints(**payload)
        return {"status": "ok", "function": "enforce_peak_constraints", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_veilige_offerte", summary="bereken_veilige_offerte")
def endpoint_bereken_veilige_offerte(payload: dict = Body(...)):
    """Bereken een veilige offerte met harde margegarantie. Valideer IBAN en invoer, pas volumekorting toe, garandeer minimale brutomarge van 8% boven inkoopprijs, en bereken BTW via bestaande modules. Retourneer een dict met status, prijzen en margeflag."""
    try:
        res = bereken_veilige_offerte(**payload)
        return {"status": "ok", "function": "bereken_veilige_offerte", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/verify_battery_invariants", summary="verify_battery_invariants")
def endpoint_verify_battery_invariants(payload: dict = Body(...)):
    """Valideert wiskundige en fysieke invarianten (SOC-grenzen [0, 100%], maximale omvormervermogens, gelijktijdigheid van laden/ontladen = 0) van een batterijschema met behulp van de Z3 SMT solver. Input: schedule (List[Dict[str, float]]) en battery_spec (Dict[str, float]). Output: bool."""
    try:
        res = verify_battery_invariants(**payload)
        return {"status": "ok", "function": "verify_battery_invariants", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/optimaliseer_thuisbatterij_arbitrage_snake", summary="optimaliseer_thuisbatterij_arbitrage_snake")
def endpoint_optimaliseer_thuisbatterij_arbitrage_snake(payload: dict = Body(...)):
    """Implementeer een vereenvoudigd O(n) algoritme (met cyclomatic complexity <= 10) dat voor elke 15-minuut interval de optimale laad- en ontlaadvermogens (kW) berekent."""
    try:
        res = optimaliseer_thuisbatterij_arbitrage_snake(**payload)
        return {"status": "ok", "function": "optimaliseer_thuisbatterij_arbitrage_snake", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_thuisbatterij_piekafvlakking", summary="bereken_thuisbatterij_piekafvlakking")
def endpoint_bereken_thuisbatterij_piekafvlakking(payload: dict = Body(...)):
    """Berekent de vereenvoudigde gepersonaliseerde piekafvlakking van een thuisbatterij op basis van een kwartierprofiel en een target piek, met type-hints (net_load_profile: List[float], max_capacity_kwh: float, max_power_kw: float, target_peak_kw: float) -> Tuple[float, List[float]]."""
    try:
        res = bereken_thuisbatterij_piekafvlakking(**payload)
        return {"status": "ok", "function": "bereken_thuisbatterij_piekafvlakking", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/optimaliseer_thuisbatterij_arbitrage", summary="optimaliseer_thuisbatterij_arbitrage")
def endpoint_optimaliseer_thuisbatterij_arbitrage(payload: dict = Body(...)):
    """Optimaliseer in O(n) tijd de laad- en ontlaadstrategie voor een thuisbatterij op basis van EPEX-prijzen, zonneproductie, en capaciteitstarieven, met strikte type‑hints (prices: List[float], pv: List[float], load: List[float], capacity: float, rte: float, peak_limit: float) -> List[Dict[str, float]]."""
    try:
        res = optimaliseer_thuisbatterij_arbitrage(**payload)
        return {"status": "ok", "function": "optimaliseer_thuisbatterij_arbitrage", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/bereken_thuisbatterij_piekafvlakking", summary="bereken_thuisbatterij_piekafvlakking")
def endpoint_bereken_thuisbatterij_piekafvlakking(payload: dict = Body(...)):
    """Berekent de vereenvoudigde gepersonaliseerde piekafvlakking van een thuisbatterij op basis van een kwartierprofiel en een target piek, met type-hints (net_load_profile: List[float], max_capacity_kwh: float, max_power_kw: float, target_peak_kw: float) -> Tuple[float, List[float]]."""
    try:
        res = bereken_thuisbatterij_piekafvlakking(**payload)
        return {"status": "ok", "function": "bereken_thuisbatterij_piekafvlakking", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/veilige_deling", summary="veilige_deling")
def endpoint_veilige_deling(payload: dict = Body(...)):
    """Schrijf een Python functie 'veilige_deling(a: float, b: float) -> float' die a deelt door b. Als b gelijk is aan 0, moet de functie 0.0 teruggeven in plaats van een crash."""
    try:
        res = veilige_deling(**payload)
        return {"status": "ok", "function": "veilige_deling", "result": res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

