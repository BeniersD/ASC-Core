# METIS Software Factory — Geverifieerde Module Catalogus

Alle onderstaande modules zijn formeel en functioneel geverifieerd door de METIS Release Gate.

| Module | Functie | Beschrijving | Audit Bewijs |
| :--- | :--- | :--- | :--- |
| `src/issue_1.py` | `bereken_btw` | Bereken het BTW-bedrag op basis van een gegeven bedrag en percentage (standaard 21.0) en rond het resultaat af op 2 decimalen. Retourneer 0.0 als het bedrag kleiner of gelijk is aan 0. | `provenance/issue_1_audit.json` |
| `src/issue_2.py` | `valideer_iban` | Valideer een Belgische IBAN door eerst alle witruimte te verwijderen, te controleren of de string begint met 'BE', en te verifiëren dat de totale lengte exact 16 tekens is waarbij de laatste 14 tekens cijfers zijn. | `provenance/issue_2_audit.json` |
| `src/issue_4.py` | `maak_factuur_overzicht` | Valideer een IBAN en bereken het factuuroverzicht (netto, btw, totaal) op basis van het netto bedrag en het BTW-percentage. | `provenance/issue_4_audit.json` |
| `src/task_001.py` | `None` | Schrijf een Python functie 'veilige_deling(a: float, b: float) -> float' die a deelt door b. Als b gelijk is aan 0, moet de functie 0.0 teruggeven in plaats van een crash. | `provenance/task_001_audit.json` |
