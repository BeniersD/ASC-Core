# METIS Software Factory — Geverifieerde Module Catalogus

Alle onderstaande modules zijn formeel en functioneel geverifieerd door de METIS Release Gate.

| Module | Tier | Functie | Beschrijving | Audit Bewijs |
| :--- | :---: | :--- | :--- | :--- |
| `src/issue_1.py` | `S2` | `bereken_btw` | Bereken het BTW-bedrag op basis van een gegeven bedrag en percentage (standaard 21.0) en rond het resultaat af op 2 decimalen. Retourneer 0.0 als het bedrag kleiner of gelijk is aan 0. | `provenance/issue_1_audit.json` |
| `src/issue_12.py` | `S2` | `bereken_belastbaar_loon` | Bereken het belastbaar loon door de wettelijke RSZ-aftrek van 13.07% af te trekken van het brutoloon en het resultaat af te ronden op 2 decimalen. Type-hint: (brutoloon: float) -> float. | `provenance/issue_12_audit.json` |
| `src/issue_14.py` | `S2` | `bereken_fietsvergoeding` | Berekent de netto fietsvergoeding op basis van kilometers per enkele reis, aantal gewerkte dagen en een jaarlijks plafond. De vergoeding is 0.35 euro per kilometer voor de heen-en-terug reis per dag. Retourneert een float. | `provenance/issue_14_audit.json` |
| `src/issue_15.py` | `S2` | `bereken_maaltijdcheques` | Berekent de totale inhouding voor de werknemer en de totale kost voor de werkgever voor een gegeven aantal maaltijdcheques, met validatie van de wettelijke Belgische maxima voor de bijdragen. | `provenance/issue_15_audit.json` |
| `src/issue_16.py` | `S2` | `bereken_overuren_toeslag` | Berekent de totale bruto toeslag voor overuren waarbij weekdagentoestanden 50% extra en weekendtoestanden 100% extra worden vergoed, gebaseerd op het uurloon. Retourneert het resultaat afgerond op 2 decimalen. | `provenance/issue_16_audit.json` |
| `src/issue_17.py` | `S2` | `valideer_rijksregisternummer` | Schrijf een Python functie 'valideer_rijksregisternummer(rrn: str) -> bool' die valideert of een Belgisch rijksregisternummer geldig is op basis van het modulo-97 controlegetal. | `provenance/issue_17_audit.json` |
| `src/issue_2.py` | `S2` | `valideer_iban` | Valideer een Belgische IBAN door eerst alle witruimte te verwijderen, te controleren of de string begint met 'BE', en te verifiëren dat de totale lengte exact 16 tekens is waarbij de laatste 14 tekens cijfers zijn. | `provenance/issue_2_audit.json` |
| `src/issue_4.py` | `S2` | `maak_factuur_overzicht` | Valideer een IBAN en bereken het factuuroverzicht (netto, btw, totaal) op basis van het netto bedrag en het BTW-percentage. | `provenance/issue_4_audit.json` |
| `src/issue_7.py` | `S2` | `bereken_veilige_offerte` | Bereken een veilige offerte met harde margegarantie. Valideer IBAN en invoer, pas volumekorting toe, garandeer minimale brutomarge van 8% boven inkoopprijs, en bereken BTW via bestaande modules. Retourneer een dict met status, prijzen en margeflag. | `provenance/issue_7_audit.json` |
| `src/task_001.py` | `S2` | `None` | Schrijf een Python functie 'veilige_deling(a: float, b: float) -> float' die a deelt door b. Als b gelijk is aan 0, moet de functie 0.0 teruggeven in plaats van een crash. | `provenance/task_001_audit.json` |
