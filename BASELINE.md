# ASC-Core — Baseline (2026-12-11)

**Status**: Fase 1-3 functioneel, Fase 4-6 nog niet gestart.

## Wat werkt

### Kern (Fase 1-2)
- **5 rollen**: engineer, verifier, chaos_qa, reviewer, spec_refiner
- **Review loop** met convergentie (max 5 iteraties, dan escalatie)
- **11 gates**: G0 (schema), G1 (syntax), G3 (bandit), G4 (mypy), G5 (ruff), G6 (performance), G7 (sandbox+assertions), G9 (mutation), G10 (provenance), G11 (reviewer)
- **Equivalent-mutant detectie** in chaos_qa
- **G7-feedback** toont welke assertion faalde (lokaal bewezen)
- **Spec_refiner** met append (niet replace) + retry + validatie

### Infrastructuur
- **AI-router** met 9 providers, task-type selectie, reputatie, rate-limits
- **Sandbox** met `setrlimit` + netwerk-blokkade
- **Provenance**: 130+ audits in `provenance/archive/`, content-addressed
- **Batch runner**: sequentieel + parallel (matrix)
- **Spec fixer**: mechanisch (4 specs) + AI (per spec, retry)

### Workflows
- `01_intake_architect.yml` — issue → spec
- `03_dev_factory.yml` — oude factory (nog actief, moet uit)
- `batch_run_parallel.yml` — 10 parallel, random provider
- `smoke_test.yml` — 1 spec, echte LLM
- `refine_test.yml` — spec_refiner op 1 spec
- `spec_fix.yml` — AI-reparatie van G0-fails

## Wat niet werkt (bekend)

### Regressies na batch-run 2026-12-10
- 6 specs die eerder OK waren, escaleren nu (issue_40, 43, 56, 70, 74, 75)
- Oorzaak: LLM-non-determinisme + provider-affiniteit (inmiddels gerevert)
- 3 spec_fixer fixes zijn niet gecommit (issue_59, 72, 73)

### Structurele problemen
- **G7-detail in GitHub Actions**: toont soms "assertion failed" i.p.v. welke assertie
- **`05_cloud_and_dashboard.yml`** race: botst met batch-commits (retry-loop werkt nu)
- **Spec-fix workflow** commit-stap faalt soms (geen retry-loop)
- **issue_83** (`bereken_eco_loon`) heeft spec maar geen code

## Baseline-cijfers — DEFINITIEF (2026-12-12, 28 specs)

**Status: Fase 3 voltooid. Alle actieve modules door de kernel.**

| Resultaat | Aantal | Was |
|---|---|---|
| **OK** | **28/28** | 8/29 |
| Escalate | 0 | 14 |
| G0-fail | 0 | 6 |
| No-code | 0 | 1 |
| Crashed | 0 | 0 |

(28 i.p.v. 29 omdat `issue_83` gearchiveerd is — spec was nooit gesplitst in modules.)

**Grootste verbeteringen**:
- "Skip als al OK": bestaande code wordt niet overschreven (iter=0 voor de meeste specs)
- Type-aware + parameter-hint assertion generator (geen AI, gegarandeerd correct)
- Sandbox `__future__` import fix (structurele bug)
- Auto-fix `criticality_tier` in `batch_runner` (race met `auto_fixer` opgelost)
- Placeholder-detectie in `spec_schema` (`assert True`/`False` geweigerd)
- Circuit breaker in `ai_router` (falende providers overgeslagen)

**Compliance Fase 1 voltooid**:
- `SECURITY.md`, `DATA_CLASSIFICATION.md`, `COMPLIANCE.md`
- `factory/infra/audit_verifier.py` — 148/148 audits geldig
- `require_gdpr_safe` in AI-router
- CI-gates: `pip-audit --strict`, `gitleaks`, `compliance.yml`

## Volgende fases

### Fase 2 — Compliance afmaken (1-2 uur)
- `INCIDENT_RESPONSE.md` (NIS2-conform)
- `HUMAN_OVERSIGHT.md` (AI Act Art. 14)
- `SBOM.md` + `requirements.txt` met hashes
- `factory/infra/logging.py` (gestructureerd loggen)
- `factory/infra/tombstone.py` (GDPR Art. 17)

### Fase 3 — Certificeerbaar (2-3 uur)
- `AIMS.md` (ISO 42001)
- `SoA.md` (Statement of Applicability)
- `DPIA.md` (GDPR Art. 35)
- `AI_ACT_CONFORMITY.md`
- Branch protection op `main`
- `CODEOWNERS`

### Fase 4 — Zelfcorrectie (2-3 uur)
- `factory/improvement/observer.py` (leest metrics, detecteert patronen)
- `factory/improvement/auto_fixer.py` (past juiste fix toe per categorie)

### Fase 5 — Uitfaseren oude architectuur (1 dag)
- `03_dev_factory.yml` uitschakelen
- Paper-divisie repareren of verwijderen
- Dashboard updaten met nieuwe cijfers

### Fase 6 — Organisatie-uitbreiding (weken)
- Science-subsysteem (interne monografieën met Z3-verificatie)
- Exploration-subsysteem (voorstellen op basis van knowledge graph)
- Sterfte-mechanisme (rollen/modules die 30 dagen niet gebruikt zijn → archief)

---

## Historische baseline (voor vergelijking)

## Baseline-cijfers (2026-12-10, 29 specs)

| Resultaat | Aantal | Was |
|---|---|---|
| OK | **17** | 8 |
| Escalate | **5** | 14 |
| G0-fail | **6** | 6 |
| No-code | **1** | 1 |
| Crashed | **0** | 0 |

**Grootste sprong**: "skip als al OK"-fix — 17 specs kwamen door zonder LLM-call (iter=0), omdat de bestaande code al correct was. De kernel overschrijft goede code niet meer.

**Wat nog faalt**:
- 5 escalates: issue_12, 13, 61, 69 (allemaal G7) + issue_7 (G11)
- 6 G0-fails: issue_4, 59, 68, 72, 73, task_001
- 1 no-code: issue_83

## Volgende stappen (prioriteit)

### Direct (1-2 uur)
1. **Fix spec-fix commit-race**: retry-loop toevoegen aan `spec_fix.yml`
2. **Re-run 3 spec fixes** (59, 72, 73) → +3 OK
3. **Verifieer G7-feedback** in GitHub Actions (audit toont nu wel/geen detail?)

### Kort (1 dag)
4. **Analyseer 5 hardnekkige escalates** (15, 16, 42, 61, 69): per module bekijken of spec_refiner of diepere fix nodig is
5. **issue_83 code schrijven** (of spec verwijderen)
6. **Oude factory uitzetten** (`03_dev_factory.yml` uitschakelen, vervangen door nieuwe kernel)

### Middellang (Fase 4)
7. **Continuous improvement laag**: observer (metrics verzamelen) → analist (patronen) → evolueerder (voorstellen) → ratificeerder (grondwet-check)
8. **`org/roles.json`** als data i.p.v. code
9. **Cost governor** (LLM-budget per run)

### Lang (Fase 5-6)
10. **Science-subsysteem** (interne monografieën, Z3-geverifieerd)
11. **Exploration-subsysteem** (voorstellen op basis van knowledge graph)
12. **Sterfte-mechanisme** (rollen/modules die 30 dagen niet gebruikt zijn → archief)

## Regels die gelden (CONSTITUTION.md)

1. Geen waiver — falende gate = reject
2. Geen goalpost-moving — drempels immutabel
3. Geen destructief geheugen — audits worden gearchiveerd
4. Geen in-process exec — sandbox verplicht
5. Geen niet-reproduceerbare hashes — content-addressed
6. Geen continue-on-error in PASS/FAIL-gates
7. Geen merge-strategie die werk weggooit
8. Geen ongefilterde issue-input
9. Recht om te falen — escalatie is informatie

## Bestanden om te kennen

| Pad | Doel |
|---|---|
| `CONSTITUTION.md` | De 9 regels |
| `factory/spec_schema.py` | G0-validatie |
| `factory/quality_policy.py` | Drempels per tier |
| `factory/gate_contract.py` | 12 gates × 4 tiers |
| `factory/network/review_loop.py` | De convergentielus |
| `factory/network/batch_runner.py` | Batch-verwerking |
| `factory/roles/` | De 5 rollen |
| `factory/ai_providers/` | Router-config, selector, telemetry |
| `metrics/batch_*.json` | Batch-resultaten |
| `provenance/archive/` | Alle audits |

## Hoe verder te gaan

**Bij twijfel**: kijk naar `metrics/batch_*.json` (laatste batch) en `provenance/archive/*_batch.json` (per-spec details). De data liegt niet.

**Voor nieuwe features**: eerst CONSTITUTION.md checken. Als de feature de grondwet raakt, is het een Owner-beslissing, geen agent-beslissing.
