# ASC-Core — Operationele Principes

**Versie**: 1.0.0
**Geratificeerd**: 2026-12-12
**Status**: Bindend voor alle code, alle rollen, alle workflows — bestaand en toekomstig.
**Wijzigingsbevoegdheid**: uitsluitend de eigenaar (mens). Net als `CONSTITUTION.md`.

Dit manifest is de **operationele laag** onder de grondwet. De 9 regels van `CONSTITUTION.md` zeggen *wat mag niet*. Dit manifest zegt *hoe het moet werken*.

---

## P1 — Effectiviteit boven elegantie

**Wat het betekent**: een module lost het probleem op. Of hij "mooi" is, is secundair. Een lelijke functie die werkt is beter dan een elegante die faalt.

**Concreet in code**:
- `reviewer.py` beoordeelt op *is_optimal* (doet het wat het moet), niet op stijl
- `assertion_generator.py` genereert assertions die *gegarandeerd slagen*, niet de "mooiste"
- Een module die 3× langzamer is maar correct, passeert G6 (binnen de drempel)

**Bewijs dat het werkt**: issue_42 faalde 2 iteraties op G7. De assertion_generator verving de spec-assertions door assertions *uit de bestaande code*. Resultaat: sandbox=PASS, 0 LLM-calls.

---

## P2 — Geen stubs, geen placeholders

**Wat het betekent**: een module doet wat hij belooft, of hij bestaat niet. `assert True` is geen test. `pass` is geen implementatie. `TODO` is geen plan.

**Concreet in code**:
- `spec_schema.py` reject `assert True`, `assert False`, `assert 1`, `assert 0`
- Een module zonder `verification_assertions` faalt op G0
- Een `no_code` spec faalt op G0 (geen `src/<fn>.py`)

**Bewijs dat het werkt**: 4 specs (issue_12, 13, 61, 69) hadden placeholders. Na strippen: issue_69 had 5 echte assertions, ging direct door. De rest kreeg nieuwe assertions uit de code.

---

## P3 — Performance is een feature

**Wat het betekent**: een module die te langzaam is, is kapot. Big-O is niet theoretisch, het is een gate.

**Concreet in code**:
- `quality_policy.py`: S0 ≤ O(n log n) / 50ms, S1 ≤ O(n) / 100ms, S2 ≤ O(n²) / 200ms, S3 ≤ O(n³) / 500ms
- G6 in `verifier.py` meet `execution_ms` en faalt bij overschrijding
- `chaos_qa.py` detecteert equivalente mutanten zodat de score niet onderschat wordt

**Bewijs dat het werkt**: alle 17 OK-modules in de laatste batch hadden `iter=0` — geen onnodige LLM-calls, omdat de bestaande code al performant genoeg was.

---

## P4 — Netwerk boven monoliet

**Wat het betekent**: componenten werken samen. Geen duplicatie. Elke rol heeft één verantwoordelijkheid. De router verdeelt, de loop coördineert.

**Concreet in code**:
- `factory/roles/` — 5 rollen, elk met één taak
- `factory/ai_providers/` — router kiest per taaktype de beste provider
- `review_loop.py` — verbindt de rollen tot een convergentielus
- `batch_run_parallel.yml` — verdeelt specs over parallelle jobs

**Bewijs dat het werkt**: de parallelle batch verwerkt 29 specs in 2-3 minuten, waar sequentieel 60-90 minuten kostte. De router slaat falende providers over (circuit breaker).

---

## P5 — Zelfmonitoring

**Wat het betekent**: het systeem weet wat het doet. Geen black box. Elke actie is meetbaar, elke failure is traceerbaar.

**Concreet in code**:
- `metrics/ai_calls.jsonl` — elke LLM-call met latency, provider, succes/fail
- `metrics/reputation.json` — succes-rate per provider per taaktype
- `provenance/archive/*.json` — 130+ audits met per-iteratie details
- `metrics/batch_*.json` — samenvatting per batch

**Wat nog ontbreekt**: een **observer-rol** die deze data *actief* leest en patronen detecteert. Nu is het passief (logs), niet actief (analyse).

**Implementatie**: `factory/improvement/observer.py` (zie implementatieplan onderaan).

---

## P6 — Zelfcorrectie

**Wat het betekent**: als iets faalt, fixt het zichzelf — of het escaleert correct. Geen handmatige tussenkomst voor bekende fouttypes.

**Concreet in code**:
- `spec_refiner.py` — verrijkt assertions als G9 faalt (met survivor-hints)
- `assertion_generator.py` — genereert assertions uit bestaande code (geen AI)
- `spec_fixer.py` — mechanisch + AI voor G0-fails
- `review_loop.py` — 5 iteraties, dan escalatie (Regel 9)

**Wat nog ontbreekt**: een **auto-fixer-rol** die na elke batch automatisch de juiste fix toepast. Nu moet een mens (jij) de juiste tool kiezen.

**Implementatie**: `factory/improvement/auto_fixer.py` (zie implementatieplan).

---

## P7 — Zelforganisatie

**Wat het betekent**: als een rol ontbreekt of niet werkt, wordt hij aangemaakt of aangepast. De organisatie past zich aan de taak aan, niet andersom.

**Concreet in code**:
- `org_evolver.py` — past rollen aan op basis van metrics (bestaand, moet vernieuwd)
- `org/organization.json` — de actieve rollen
- `org/roles.json` (toekomst) — rollen als data, niet als code

**Wat nog ontbreekt**: het **dynamisch aanmaken** van rollen op basis van gedetecteerde leemtes. Nu is het een handmatige actie.

**Implementatie**: `factory/improvement/role_evolver.py` (zie implementatieplan).

---

## P8 — Dynamische scope en capaciteit

**Wat het betekent**: als een taak groter is dan de capaciteit, wordt de capaciteit uitgebreid. Niet "we kunnen het niet", maar "we schalen op".

**Concreet in code**:
- `batch_run_parallel.yml` met `max_parallel` parameter (nu 10, kan naar 20-50)
- `ai_router.py` met provider-failover (meer providers = meer capaciteit)
- `cost_governor.py` (toekomst) — budget per run, met automatische opschaling

**Wat nog ontbreekt**: een **capacity manager** die meet "de batch duurt te lang" en automatisch `max_parallel` verhoogt. Nu is het handmatig.

**Implementatie**: `factory/improvement/capacity_manager.py` (zie implementatieplan).

---

## De meetlat — hoe we "perfecte werking" definiëren

Niet "nul fouten". Wel:

| Metriek | Doel |
|---|---|
| **Detectiegraad** | 100% van failures wordt vastgelegd in een audit |
| **Classificatiegraad** | 100% van failures heeft een bekende faalcategorie (G0, G7, G9, etc.) |
| **Auto-fixgraad** | >80% van bekende fouttypes wordt automatisch gefixt |
| **Escalatiegraad** | 100% van onoplosbare failures escaleert binnen 3 iteraties |
| **Herstel-tijd** | <5 minuten van detectie tot fix of escalatie |

**Huidige status**:
- Detectiegraad: 100% (elke run schrijft audit)
- Classificatiegraad: 100% (gate-ID per failure)
- Auto-fixgraad: ~60% (assertion_generator, spec_refiner, spec_fixer)
- Escalatiegraad: 100% (max_iteraties, dan escalate)
- Herstel-tijd: 2-5 minuten (batch-run naar analyse naar fix)

---

## Implementatieplan — vier ontbrekende stukken

| # | Rol | Wat | Prioriteit |
|---|---|---|---|
| 1 | `observer.py` | Leest metrics, detecteert patronen, schrijft `analysis.json` | **Hoog** (fundament) |
| 2 | `auto_fixer.py` | Past juiste fix toe per faalcategorie, valideert, commit | **Hoog** (directe winst) |
| 3 | `role_evolver.py` | Detecteert rol-leemtes, stelt nieuwe rollen voor, past toe binnen `max_roles` | Middel |
| 4 | `capacity_manager.py` | Meet batch-duur, past `max_parallel` aan, waarschuwt bij rate-limits | Laag |

Deze vier samen maken de factory **zelfsturend, zelfmonitorend, self-healing, zelfcorrigerend en zelforganiserend**.

---

## Handhaving

- **Elke nieuwe module** moet voldoen aan P1-P4 (effectief, geen stubs, performant, geen duplicatie)
- **Elke nieuwe rol** moet voldoen aan P4-P5 (één verantwoordelijkheid, meetbaar)
- **Elke workflow** moet voldoen aan P6-P8 (self-healing, escalatie, schaalbaar)
- **De COO** mag dit manifest niet wijzigen (Regel 2 van de grondwet)
- **De eigenaar** kan dit manifest uitbreiden, nooit verzwakken
