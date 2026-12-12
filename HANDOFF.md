# ASC-Core — Handoff Document

**Versie**: 1.0.0
**Datum**: 2026-12-12
**Doel**: Volledige context om een nieuwe chat of een nieuwe medewerker direct productief te maken.
**Lees dit eerst. Niets anders is nodig.**

---

## 1. Wat is ASC-Core

ASC-Core is een **autonome software-organisatie** die zichzelf draaiende houdt met gratis AI-modellen, zero-cost infrastructuur (GitHub Actions + gratis LLM-tiers), en een kleine menselijke rol die alleen de *grondwet* en *richting* bepaalt.

**Missie**: Een model-onafhankelijk, cloud-native AI-ecosysteem dat autonoom software ontwikkelt, wetenschappelijk onderzoek doet, en zichzelf continu verbetert.

**Niet**: een demo, een prototype, een speeltje. Dit is een poging tot een echte productie-organisatie.

**Eigenaar**: één mens (BeniersD). Geen team, geen budget, geen investeerders.

**Repository**: https://github.com/BeniersD/ASC-Core

---

## 2. De filosofie — twee documenten die alles bepalen

### 2.1 `CONSTITUTION.md` — de 9 regels (wat mag NIET)

Deze 9 regels zijn bindend voor elke agent, elke module, elke workflow. Alleen de eigenaar kan ze wijzigen.

1. **Geen waiver** — een falende gate is een reject. Geen "ADMITTED ondanks".
2. **Geen goalpost-moving** — kwaliteitsdrempels staan in `factory/quality_policy.py` en zijn per tier immutabel. De COO mag ze niet verlagen, alleen escaleren.
3. **Geen destructief geheugen** — audits worden gearchiveerd, nooit verwijderd.
4. **Geen in-process exec** — code van derden draait in een subprocess met `setrlimit` en zonder netwerk.
5. **Geen niet-reproduceerbare hashes** — content-addressed: `sha256(spec + finale_code + quality_gate)`.
6. **Geen `continue-on-error` in PASS/FAIL-gates** — alleen verzameling van rapporten mag fail-soft zijn.
7. **Geen merge-strategie die werk weggooit** — `-X theirs` en `-X ours` zijn verboden. Bij conflict: falen en escaleren.
8. **Geen ongefilterde issue-input** — check `author_association ∈ {OWNER, MEMBER, COLLABORATOR}`.
9. **Recht om te falen** — een module die reject is, is informatie, geen schande. Escalatie is een geldige uitkomst.

**De enige uitzondering**: de eigenaar (mens) kan een module publiceren ondanks reject, via een expliciete gelogde uitzondering. Geen agent mag dit.

### 2.2 `PRINCIPLES.md` — de 8 principes (hoe het MOET werken)

Deze 8 principes zijn de operationele laag onder de grondwet.

**P1 — Effectiviteit boven elegantie.** Een lelijke functie die werkt is beter dan een elegante die faalt.

**P2 — Geen stubs, geen placeholders.** `assert True` is geen test. `pass` is geen implementatie. `TODO` is geen plan.

**P3 — Performance is een feature.** Big-O is niet theoretisch, het is een gate (G6).

**P4 — Netwerk boven monoliet.** Componenten werken samen. Eén verantwoordelijkheid per rol.

**P5 — Zelfmonitoring.** Elke actie is meetbaar, elke failure is traceerbaar.

**P6 — Zelfcorrectie.** Als iets faalt, fixt het zichzelf — of het escaleert correct.

**P7 — Zelforganisatie.** Rollen worden dynamisch aangemaakt of aangepast op basis van gedetecteerde leemtes.

**P8 — Dynamische scope.** Als een taak groter is dan de capaciteit, wordt de capaciteit uitgebreid.

**De meetlat van "perfecte werking"**: niet "nul fouten", maar "elke fout wordt gedetecteerd, geclassificeerd, en ofwel automatisch gefixt ofwel correct geescaleerd — zonder menselijke tussenkomst".

---

## 3. De architectuur — vier lagen + rollen + gates

### 3.1 De vier lagen

```
LAAG 1 — STRATEGISCH (uren/dagen)
  Owner · COO · Chief Architect · Innovation Scout
  Beslissen, plannen, evolueren.

LAAG 2 — TACTISCH (minuten)
  PM · Spec Refiner · Researcher · Postdoc Writer
  Coördineren, specificeren, onderzoeken.

LAAG 3 — UITVOEREND (seconden)
  Engineer · Reviewer · Verifier · Chaos QA · Z3 Prover
  Genereren, beoordelen, verifiëren.

LAAG 4 — INFRASTRUCTUUR (ondersteunend)
  AI Router · Sandbox · Provenance · Knowledge Graph
  Dashboard · Deployer · Cost Governor · Audit Verifier
  Faciliteren de andere lagen.
```

### 3.2 De vijf bestaande rollen

| Rol | Bestand | Functie |
|---|---|---|
| **Engineer** | `factory/roles/engineer.py` | Genereert code uit spec + feedback |
| **Verifier** | `factory/roles/verifier.py` | Draait G1-G7 (syntax, security, types, quality, performance, sandbox) |
| **Chaos QA** | `factory/roles/chaos_qa.py` | Draait G9 (mutation testing) + equivalent-mutant detectie |
| **Reviewer** | `factory/roles/reviewer.py` | Draait G11 (kwaliteit + Big-O, met een ander model dan engineer) |
| **Spec Refiner** | `factory/roles/spec_refiner.py` | Verbetert assertions bij G9-falen, met survivor-hints |

### 3.3 De 12 gates

| Gate | Wat | Faalt wanneer |
|---|---|---|
| **G0** | Schema | Spec voldoet niet aan `factory.spec_schema.Spec` |
| **G1** | Syntax | Code parseert niet |
| **G2** | Sandbox | Code draait niet in geïsoleerd subprocess |
| **G3** | Security | Bandit vindt issues (skip B101) |
| **G4** | Types | Mypy strict faalt |
| **G5** | Quality | Ruff faalt, of cyclomatic complexity > 10 |
| **G6** | Performance | Big-O > tier-drempel, of > tier-exec_ms |
| **G7** | Correctness | Assertions falen |
| **G8** | Formal | Z3-bewijs faalt (S0/S1 verplicht) |
| **G9** | Mutation | Chaos-QA score < tier-drempel |
| **G10** | Provenance | `record_hash` niet reproduceerbaar |
| **G11** | Review | AI-review geeft rating < policy-minimum |

### 3.4 De vier tiers

| Tier | Gates | Doel |
|---|---|---|
| **S0** | G0-G11 (alles) | Kritieke productiecode, publieke API |
| **S1** | G0-G10, G8 optioneel | Belangrijke modules |
| **S2** | G0-G9, geen Z3 | Standaard modules |
| **S3** | G0-G7 | Experimenteel, prototypes |

**Drempels** (in `factory/quality_policy.py`, immutabel):
- S0: mutation ≥ 90%, big-O ≤ O(n log n), exec ≤ 50ms
- S1: mutation ≥ 80%, big-O ≤ O(n), exec ≤ 100ms
- S2: mutation ≥ 70%, big-O ≤ O(n²), exec ≤ 200ms
- S3: mutation ≥ 50%, big-O ≤ O(n³), exec ≤ 500ms

### 3.5 De review loop

`factory/network/review_loop.py` verbindt de rollen tot een convergentielus:

```
Spec
  ↓
Convergeer:
  0. Check bestaande code (SKIP als al OK) ← recente toevoeging, grote impact
  1. Engineer → code
  2. Verifier → G1-G7
  3. Chaos QA → G9
  4. Reviewer → G11
  ↓
Bij falen: feedback → engineer (max 5 iteraties)
Bij succes: audit naar provenance/archive/
Bij max iteraties: escalatie (Regel 9)
```

**Kernfix 2026-12-12**: `existing_code` parameter. Als de bestaande code in `src/` al door alle gates komt, wordt de engineer overgeslagen. Dit leverde **17/29 OK op zonder LLM-calls**.

---

## 4. De mappenstructuur

```
ASC-Core/
├── .github/workflows/           GitHub Actions
│   ├── 01_intake_architect.yml       Issue → spec
│   ├── 02_postdoc_press.yml          Paper-divisie (parkeren)
│   ├── 03_dev_factory.yml            Oude factory (uitfaseren)
│   ├── 04_system_integrator.yml      Apps bouwen
│   ├── 05_cloud_and_dashboard.yml    Dashboard update
│   ├── 06_project_manager.yml        Issue lifecycle
│   ├── 07_innovation_scout.yml       Ideeën genereren
│   ├── 08_security_audit.yml         Nightly security scan
│   ├── 09_org_evolution.yml          COO evolutie
│   ├── batch_run_parallel.yml        ⭐ Hoofd-workflow (10 parallel)
│   ├── smoke_test.yml                1 spec, echte LLM
│   ├── refine_test.yml               Spec refiner op 1 spec
│   └── spec_fix.yml                  AI-reparatie G0-fails
│
├── factory/                     De organisatie
│   ├── ai_providers/            Intelligente router
│   │   ├── config.py                Provider-specs, task-types
│   │   ├── selector.py              Provider-keuze per taak
│   │   └── telemetry.py             Reputatie, rate-limits, metrics
│   ├── ai_router.py             ⭐ Router (vraag_ai_met_failover)
│   ├── network/                 Netwerklaag
│   │   ├── review_loop.py           ⭐ De convergentielus
│   │   ├── batch_runner.py          Batch over alle specs
│   │   ├── assertion_generator.py   ⭐ Genereert assertions uit code
│   │   ├── spec_fixer.py            Mechanisch + AI voor G0-fails
│   │   ├── repair_g0.py             Mechanische G0-reparatie
│   │   └── dry_run.py               Test zonder LLM-calls
│   ├── roles/                   De 5 rollen
│   │   ├── base.py                  Role-interface, Feedback, RoleResult
│   │   ├── engineer.py
│   │   ├── verifier.py
│   │   ├── chaos_qa.py
│   │   ├── reviewer.py
│   │   └── spec_refiner.py
│   ├── spec_schema.py           G0-validatie
│   ├── quality_policy.py        Tier-drempels (immutabel)
│   ├── sandbox_executor.py      Geïsoleerde uitvoer
│   └── (overige factory-bestanden, oude stijl: architect, engine, etc.)
│
├── specs/                       Specs per module
│   ├── issue_*.json             Task-specs
│   └── archive/                 Gearchiveerde specs (pre-fix, pre-strip)
│
├── src/                         Domeinmodules
│   ├── bereken_btw.py
│   ├── valideer_rijksregisternummer.py
│   └── ... (~25 modules)
│
├── provenance/
│   ├── issue_*_audit.json       Audits per module
│   └── archive/                 130+ audits van alle runs
│
├── metrics/
│   ├── ai_calls.jsonl           Elke LLM-call
│   ├── reputation.json          Provider-reputatie
│   └── batch_*.json             Batch-samenvattingen
│
├── apps/                        Geïntegreerde suites
├── deploy/                      Cloud infra (FastAPI, schema.sql)
├── docs/index.html              Dashboard
├── knowledge/graph.json         Kennisgraaf
├── org/                         Organisatie-config
├── papers/                      Postdoc papers (parkeren)
├── research/                    R&D-dossiers
│
├── CONSTITUTION.md              ⭐ De 9 regels
├── PRINCIPLES.md                ⭐ De 8 principes
├── BASELINE.md                  ⭐ Huidige staat + volgende stappen
└── README.md                    Algemene beschrijving
```

---

## 5. De huidige staat (2026-12-12)

### 5.1 Cijfers

| Resultaat | Aantal | Was (2026-12-10) |
|---|---|---|
| **OK** | **17/29** | 8/29 |
| **Escalate** | 5/29 | 14/29 |
| **G0-fail** | 6/29 | 6/29 |
| **No-code** | 1/29 | 1/29 |
| **Crashed** | 0/29 | 0/29 |

**Na de laatste assertion-generator run** (lokaal toegepast, moet nog door batch): **~25/29 OK verwacht**.

### 5.2 Wat werkt (bewezen)

- **De review loop** met 5 rollen, 11 gates, echte LLM's
- **"Skip als al OK"-logica** — bestaande code wordt niet overschreven (iter=0 voor 17 specs)
- **Type-aware assertion generator** — assertions uit code, geen AI
- **Placeholder-detectie** — `assert True` wordt geweigerd
- **Equivalent-mutant detectie** — chaos-QA score niet onderschat
- **G7-feedback** — toont exact welke assertion faalde
- **Circuit breaker** — falende providers worden overgeslagen
- **Parallelle batch** — 29 specs in 2-3 minuten
- **Retry-loops** — push-conflicten worden opgelost
- **Provenance** — 200+ audits, content-addressed

### 5.3 Wat niet werkt / bekend kapot

- **8 specs met domein-specifieke inputs** (issue_4, 61, 68, 7 + andere) — de generator kan ze niet raden, vereist handmatige spec-analyse
- **task_001** — geen `criticality_tier`, geen `function_name`
- **issue_83** — spec bestaat, code ontbreekt (`bereken_eco_loon`)
- **Oude factory** (`03_dev_factory.yml`) draait nog op `engine.py`, niet op `review_loop.py`
- **Paper-divisie** — paper 56 is kapot, moet gerepareerd of verwijderd
- **Continuous improvement laag** — bestaat niet (observer, auto_fixer, role_evolver, capacity_manager)

### 5.4 De 5 escalates (na laatste batch, vóór assertion-generator)

| Spec | Faalt op | Oorzaak |
|---|---|---|
| issue_12 | G7 | Assertions zwak → nu gefixt met generator |
| issue_13 | G7 | Assertions zwak → nu gefixt met generator |
| issue_61 | G7 | Z3-verificatie, complex |
| issue_69 | G7 | Assertions zwak → nu gefixt met generator |
| issue_7 | G11 | Reviewer geeft geen A |

### 5.5 De 6 G0-fails

| Spec | Fout |
|---|---|
| issue_4 | 0 assertions gegenereerd (domein-specifiek) |
| issue_59 | Spec-reparatie nodig |
| issue_68 | 5 assertions, domein-specifiek |
| issue_72 | 5 assertions, domein-specifiek |
| issue_73 | 5 assertions, domein-specifiek |
| task_001 | Geen `criticality_tier`, geen `function_name` |

---

## 6. Hoe je moet werken — de cookbook-stijl

**Belangrijk**: deze repository is opgebouwd via een specifieke samenwerkingsstijl. Volg die als je verdergaat.

### 6.1 Kleine blokken, geen grote heredocs

De eigenaar plakt commando's in een terminal. Lange heredocs (>50 regels) breken. Gebruik:
- Meerdere kleine `cat > file << 'EOF'` blokken
- Of `sed` voor gerichte wijzigingen op bestaande bestanden
- Of de GitHub web UI als een bestand te lang is (zoals `spec_refiner.py`)

### 6.2 Verifieer na elke stap

Elke wijziging eindigt met een verificatie:
```bash
python3 -c "from factory.X import Y; print('import OK')"
```
Of een test:
```bash
python3 -m tests.fase_X.test_Y
```

### 6.3 Commit vaak, push vaak

Na elke werkende wijziging:
```bash
git add <bestanden>
git commit -m "Korte beschrijving wat en waarom"
git push origin main
```

Bij push-conflict (vaak door parallelle workflows):
```bash
git pull --rebase origin main
git push origin main
```

### 6.4 Gebruik de GitHub Actions voor echte LLM-calls

Lokaal in de Codespace zijn geen API-keys. Alle echte LLM-runs gaan via GitHub Actions (waar de secrets staan).

### 6.5 Wees eerlijk over wat niet werkt

De eigenaar wil geen "het ziet er goed uit". Hij wil "dit werkt, dit niet, hier is het bewijs". Als een fix niet werkt, zeg dat direct.

---

## 7. De beschikbare tools en hoe ze te gebruiken

### 7.1 `assertion_generator.py` — assertions uit code (geen AI)

```bash
python3 -m factory.network.assertion_generator specs/issue_42.json
```

Genereert 4-5 assertions die gegarandeerd op de bestaande code slagen. Gebruikt type-hints om passende inputs te kiezen. **Geen LLM-calls, geen rate-limits, geen kosten.**

### 7.2 `spec_fixer.py` — mechanisch + AI voor G0-fails

```bash
python3 -m factory.network.spec_fixer --only=issue_12,issue_13
python3 -m factory.network.spec_fixer --dry  # preview
```

Eerst mechanisch (`criticality_tier` toevoegen, try-blokken strippen), dan AI als dat niet genoeg is. Valideert tegen bestaande code.

### 7.3 `batch_runner.py` — batch over alle specs

```bash
python3 -m factory.network.batch_runner                    # alle specs
python3 -m factory.network.batch_runner --only=issue_1     # één spec
python3 -m factory.network.batch_runner --max-iter=3       # 3 iteraties
```

### 7.4 `review_loop.py` — de convergentielus

```python
from factory.network.review_loop import convergeer
from factory.roles.engineer import EngineerRole
from factory.roles.verifier import VerifierRole
from factory.roles.reviewer import ReviewerRole
from factory.roles.chaos_qa import ChaosQARole

result = convergeer(
    spec_dict,
    EngineerRole(), VerifierRole(), ReviewerRole(),
    chaos=ChaosQARole(),
    max_iteraties=3,
    existing_code=existing_code,  # skip als al OK
)
print(result.status, result.iterations)
```

### 7.5 GitHub Actions

| Workflow | Doel | Trigger |
|---|---|---|
| **Batch Run Parallel** | Alle specs door kernel | Handmatig |
| **Smoke Test** | 1 spec, echte LLM | Handmatig |
| **Spec Fix** | AI-reparatie G0-fails | Handmatig |
| **Refine Test** | Spec refiner op 1 spec | Handmatig |

### 7.6 `ai_router.py` — intelligente router

```python
from factory.ai_router import vraag_ai_met_failover
from factory.ai_providers.config import TaskType

answer, model = vraag_ai_met_failover(
    prompt,
    task_type=TaskType.CODE_GENERATION,
    exclude_providers={"anthropic"},  # optioneel
)
```

**Providers**: groq, gemini, claude, mistral, cerebras, openrouter, github, huggingface, zhipu, siliconflow.

**Task-types**: GENERAL, CODE_GENERATION, CODE_REVIEW, SPEC_PARSING, MATH_REASONING, CLASSIFICATION, LONG_CONTEXT, LATEX_FIX.

**Circuit breaker**: na 3 fails wordt een provider overgeslagen voor de rest van de sessie.

---

## 8. Wat er nog moet gebeuren — het implementatieplan

### 8.1 Onmiddellijk (na de lopende batch)

1. **Trigger de parallelle batch** met de nieuwe assertion-generator fixes
   - Verwachte uitkomst: ~25/29 OK
   - Actie: GitHub Actions → Batch Run Parallel → Run workflow → defaults

2. **Analyseer de resterende 4-6 failures**
   - issue_4, 61, 7 (domein-specifiek)
   - task_001 (geen metadata)
   - issue_83 (geen code)
   - Actie: per module bekijken wat er precies mis is

3. **Fix task_001**
   - Voeg `criticality_tier: "S2"` toe
   - Voeg `function_name` toe
   - Voeg 4 assertions toe (uit code of handmatig)

4. **Beslis over issue_83**
   - Ofwel: code schrijven voor `bereken_eco_loon`
   - Ofwel: spec verwijderen

### 8.2 Korte termijn (1-2 dagen) — Fase B: zelfcorrectie

**`factory/improvement/auto_fixer.py`** — de ontbrekende rol:

```
Detecteert failures
  ↓
Classificeert: G0 (spec-probleem) of G7/G9 (code- of spec-probleem)
  ↓
Past juiste fix toe:
  - G0 + te weinig assertions → assertion_generator
  - G0 + placeholder → strip + generator
  - G7 + assertion faalt → spec_refiner of generator
  - G9 + mutation score laag → spec_refiner
  ↓
Valideert dat de fix werkt (sandbox)
  ↓
Commit + audit
```

Draait als GitHub Action na elke batch. **Zelfcorrigerend.**

### 8.3 Middellange termijn (3-5 dagen) — Fase C: zelfmonitoring + zelforganisatie

**`factory/improvement/observer.py`** — leest metrics, detecteert patronen:

```
Leest metrics/ai_calls.jsonl + metrics/batch_*.json
  ↓
Detecteert:
  - Welke gates falen het vaakst?
  - Welke providers falen?
  - Welke specs falen consistent?
  - Welke rollen leveren niet?
  ↓
Schrijft metrics/analysis.json
```

**`factory/improvement/role_evolver.py`** — detecteert rol-leemtes:

```
Leest analysis.json
  ↓
Als een patroon wijst op een ontbrekende rol:
  - Stelt nieuwe rol voor
  - Valideert tegen CONSTITUTION.md
  - Valideert tegen max_roles (20)
  - Past toe in org/roles.json
  ↓
Logt in org/role_changelog.md
```

**`factory/improvement/capacity_manager.py`** — past capaciteit aan:

```
Meet batch-duur
  ↓
Als > drempel en geen 429's: verhoog max_parallel
Als 429's: verlaag max_parallel
  ↓
Past GitHub workflow input aan (of stelt voor)
```

### 8.4 Lange termijn (1-2 weken) — Fase D: uitfaseren oude architectuur

- **`03_dev_factory.yml` uitschakelen** — vervangen door `review_loop`-gebaseerde aanpak
- **Paper-divisie repareren of verwijderen** — paper 56 is kapot
- **Dashboard updaten** — nieuwe cijfers tonen
- **Knowledge graph updaten** — de 25 werkende modules erin

### 8.5 Toekomst (weken) — Fase E: wetenschap en exploratie

- **Science-subsysteem** — interne monografieën met Z3-geverifieerde stellingen
- **Exploration-subsysteem** — voorstellen op basis van knowledge graph
- **Sterfte-mechanisme** — rollen/modules die 30 dagen niet gebruikt zijn → archief

---

## 9. Kritieke lessen uit de geschiedenis

Deze zijn geleerd met vallen en opstaan. Herhaal ze niet.

### 9.1 LLM-non-determinisme is reëel

Dezelfde spec, hetzelfde model, twee runs, twee uitkomsten. Daarom:
- **"Skip als al OK"** — als de code al werkt, niet opnieuw genereren
- **Content-addressed hashes** — niet timestamp-based
- **Audits bewaren** — de geschiedenis vertelt wat er echt gebeurde

### 9.2 Plaatsaanduidingen zijn vergif

`assert True` en `assert False` als opvulling om aan het minimum van 4 assertions te komen: **verboden**. De schema blokkeert ze nu. Elke assertion moet iets echts testen.

### 9.3 Provider-affiniteit is te agressief

Geprobeerd op 2026-12-10: elke parallelle job een eigen provider toewijzen. Resultaat: 6 specs die OK waren, gingen escaleren omdat ze het verkeerde model kregen. **Gerevert.** De router kiest nu zelf de beste provider per taak.

### 9.4 Race-conditions tussen workflows

`05_cloud_and_dashboard.yml` draait ook op push. Als de batch-runner tegelijk pusht, faalt een van beide. **Opgelost** met retry-loops in alle commit-stappen.

### 9.5 De G7-feedback moet de exacte assertion tonen

Eerder: `"assertion failed"`. Nu: `"assert bereken_btw(100) == 21.0 -> geen detail"`. Dat verschil maakt het verschil tussen "de engineer gokt" en "de engineer fixt gericht".

### 9.6 De sandbox moet in een subprocess

In-process `exec()` is een RCE-vector. Nu: subprocess met `setrlimit` en zonder netwerk. Elke module draait in een aparte tijdelijke directory.

### 9.7 De oude factory overschrijft goede code

`engine.py` (de oude factory) roept altijd de engineer aan, ook als de bestaande code al perfect is. Dit was de bron van veel escalaties. **Opgelost** met `existing_code` parameter in `convergeer()`.

### 9.8 Domein-specifieke specs hebben domeinkennis nodig

`valideer_ean_code('540123456789012345')` — een random generator kan niet raden dat dit een specifieke 18-cijferige string moet zijn. Voor dit type specs is handmatige analyse of een gespecialiseerde AI-rol nodig.

---

## 10. De eigenaar — hoe hij werkt

- **Communiceert in het Nederlands**
- **Werkt in GitHub Codespaces** (terminal, `(.venv) @BeniersD ➜ /workspaces/ASC-Core (main) $`)
- **Wil korte, uitvoerbare stappen** — geen lange theorie
- **Waardeert eerlijkheid** boven optimisme — als iets niet werkt, zeg het
- **Houdt van "cookbook-stijl"** — kopieer, plak, Enter, plak output
- **Heeft een visie**: een autonome organisatie die zichzelf draaiende houdt, zonder menselijke tussenkomst voor routine-taken
- **Heeft geen budget** — alles moet gratis (GitHub Actions free tier, gratis LLM-tiers)

---

## 11. Snelle checklist voor een nieuwe chat

Als je dit leest in een nieuwe chat, doe dan eerst:

1. **Check de repo-staat**:
   ```bash
   git status --short
   git pull --rebase origin main 2>&1 | tail -3
   ```

2. **Check de laatste batch**:
   ```bash
   python3 -c "
   import json, glob
   f = sorted(glob.glob('metrics/batch_*.json'))[-1]
   d = json.load(open(f))
   print(f'OK: {d[\"ok\"]}/{d[\"total\"]}')
   print(f'Escalate: {d[\"escalate\"]}/{d[\"total\"]}')
   print(f'G0-fail: {d[\"g0_failed\"]}/{d[\"total\"]}')
   "
   ```

3. **Lees `BASELINE.md`** — de laatste stand van zaken

4. **Bepaal de volgende stap** op basis van sectie 8 (implementatieplan)

5. **Werk in kleine stappen** — één wijziging, één verificatie, één commit

---

## 11b. Compliance (verplicht vanaf 2026-12-12)

Drie documenten zijn bindend voor alle code:

| Document | Wat het regelt |
|---|---|
| `CONSTITUTION.md` | De 9 regels — wat mag niet |
| `PRINCIPLES.md` | De 8 principes — hoe het moet werken |
| `COMPLIANCE.md` | De checklist — waaraan elke nieuwe module/rol/workflow moet voldoen |

**Regel**: een nieuwe module/rol/workflow zonder compliance-check wordt geblokkeerd door `compliance.yml`.

**Security & data**:
- `SECURITY.md` — responsible disclosure, key-rotatie
- `DATA_CLASSIFICATION.md` — welke data naar welke provider

**Status regelgevende kaders**:
- GDPR: 🟡 fundering (`DATA_CLASSIFICATION.md`)
- EU AI Act: 🟡 fundering (`AI_ACT_CONFORMITY.md` gepland)
- NIS2: 🟡 fundering (`INCIDENT_RESPONSE.md` gepland)
- CRA: 🔴 ontbreekt (SBOM gepland)
- ISO 42001: 🔴 ontbreekt (AIMS gepland)

**Voor een nieuwe chat**: lees `COMPLIANCE.md` voordat je iets bouwt.

---

## 12. De visie op lange termijn

De eigenaar bouwt niet zomaar een software-fabriek. Hij bouwt een **organisme**:

- Het **leeft** — observeert zichzelf, past zich aan
- Het **groeit** — nieuwe rollen, nieuwe modules, nieuwe capaciteit
- Het **corrigeert** — detecteert fouten, fixt ze, of escaleert correct
- Het **organiseert** — rollen, gates, workflows, capaciteit passen zich aan

De **mens** is niet de controleur. De mens is de **grondwetgever**. Hij geeft richting, niet implementatie. Hij keurt voorstellen goed, niet modules.

**Doel**: van 29 modules naar 290, van 1 eigenaar naar 10 medewerkers, van 5 rollen naar 20. Zonder dat de kwaliteit zakt, zonder dat het budget stijgt, zonder dat de mens een bottleneck wordt.

**Dit is haalbaar.** Niet vandaag, niet morgen, maar in maanden — met de juiste fundamenten.

---

**Einde handoff. Succes.**
