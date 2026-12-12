# ASC-Core — Grondwet

**Versie**: 1.0.0
**Geratificeerd**: 2026-12-07
**Wijzigingsbevoegdheid**: uitsluitend de eigenaar (mens). Geen enkele autonome agent mag dit bestand aanpassen.

Dit document is bindend voor elke module in `factory/`. Een agent die een regel overtreedt, wordt geëscaleerd — niet beloond.

---

## Regel 1 — Geen waiver

Een falende gate is een reject. Er bestaat geen "ADMITTED ondanks".

**Waarom**: een gate die overruled kan worden, is geen gate. De geschiedenis van issue #56 (een kapotte PDF die als "gepubliceerd" verscheen) is het bewijs.

**Handhaving**: `factory/gate_contract.py` heeft geen `override`-pad. `quality_policy.py` heeft geen `waiver`-veld.

---

## Regel 2 — Geen goalpost-moving

Kwaliteitsdrempels staan in `factory/quality_policy.py` en zijn per tier immutabel. De COO mag ze niet verlagen; alleen escaleren.

**Waarom**: v1.1.0 verlaagde het mutation-target van 85% naar 50% "als haalbare opstap". Dat is geen evolutie, dat is capitulatie.

**Handhaving**: `quality_policy.py` gebruikt `@dataclass(frozen=True)`. `org_evolver.py` (Fase 3) mag dit bestand niet schrijven.

---

## Regel 3 — Geen destructief geheugen

Audits worden gearchiveerd, nooit verwijderd. Een `provenance/{tid}_audit.json` die niet meer geldig is, verhuist naar `provenance/archive/{tid}_v{versie}_rejected.json`.

**Waarom**: `spec_refiner.py` verwijdert nu zijn eigen bewijs. Zonder audit-keten is er geen geschiedenis, en zonder geschiedenis geen leren.

**Handhaving**: `spec_refiner.py` (Fase 2) gebruikt `archive()`, niet `os.remove()`.

---

## Regel 4 — Geen in-process exec

Code van derden draait in een subprocess met `resource.setrlimit` (CPU, geheugen) en zonder netwerktoegang. Nooit via `exec()` in het hoofdproces.

**Waarom**: `engine.py` voert LLM-code uit vóór Bandit de kans heeft gehad om gevaarlijke imports te blokkeren. Bandit is statisch; een geobfusceerde `__import__('os').system(...)` glipt erdoor.

**Handhaving**: `sandbox_executor.py` (Fase 1). `engine.py` gebruikt alleen deze.

---

## Regel 5 — Geen niet-reproduceerbare hashes

De provenance-hash is `sha256(spec_raw + finale_code + quality_gate_canonical_json)`. Geen timestamp. Geen random model-naam. Dezelfde input geeft altijd dezelfde hash.

**Waarom**: de huidige `record_hash` verschilt per run, ook als de code byte-identiek is. Dat is geen provenance, dat is een lotnummer.

**Handhaving**: `provenance.py` (Fase 2). `provenance_verifier.py` kan elke hash herberekenen.

---

## Regel 6 — Geen `continue-on-error` in PASS/FAIL-gates

Een gate die PASS/FAIL bepaalt, mag niet met `continue-on-error: true` draaien. Alleen de *verzameling* van rapporten (zoals `download-artifact`) mag fail-soft zijn.

**Waarom**: `03_dev_factory.yml` heeft `continue-on-error: true` op de build-stap. Een gefaalde build resulteert nu in een lege artifact-set en een "release" zonder inhoud.

**Handhaving**: alle workflows in `.github/workflows/` (Fase 1) gebruiken `continue-on-error` alleen buiten gates.

---

## Regel 7 — Geen merge-strategie die werk weggooit

`git merge -X theirs` en `git pull --rebase -X ours` zijn verboden. Bij conflict faalt de merge en wordt geëscaleerd.

**Waarom**: in een 20-parallelle matrix gooit `-X theirs` stilzwijgend andermans werk weg. Dat is dataverlies, geen merge.

**Handhaving**: `03_dev_factory.yml` (Fase 1) gebruikt `git merge --no-ff` zonder strategy-flags.

---

## Regel 8 — Geen ongefilterde issue-input

Elke workflow die op `issues:` reageert, controleert `github.event.issue.author_association ∈ {OWNER, MEMBER, COLLABORATOR}`. Issues van buitenstaanders worden gelabeld `needs-human-review` en niet verwerkt.

**Waarom**: een publieke repo + issue-body → LLM → `exec()` → auto-merge naar `main` is een RCE-pipeline.

**Handhaving**: `01_intake_architect.yml`, `02_postdoc_press.yml` (Fase 1) hebben een `if:`-guard.

---

## Regel 9 — Recht om te falen

Een module die na drie pogingen reject is, is *informatie*, geen schande. Hij verhuist naar de leer-laag (spec-evolutie) en zijn audit wordt gearchiveerd. Na tien generaties zonder succes escaleert de PM naar de eigenaar.

**Waarom**: het systeem mag falen, zolang het falen zichtbaar is en niet wordt weggemoffeld.

**Handhaving**: `spec_refiner.py` (Fase 2). `06_project_manager.yml` (Fase 1).

---

## Aanvullend manifest

De 9 regels hierboven zijn de *grenzen* van de organisatie. Ze zeggen wat niet mag.

`PRINCIPLES.md` is de *operationele laag*: 8 principes die zeggen **hoe** de organisatie moet werken. Effectiviteit boven elegantie. Geen stubs. Performance is een feature. Netwerk boven monoliet. Zelfmonitoring, zelfcorrectie, zelforganisatie, dynamische scope.

Beide documenten zijn bindend. Bij conflict: `CONSTITUTION.md` wint.

---

## De enige uitzondering

De eigenaar (mens) kan een module publiceren ondanks een reject. Dat gebeurt via een **expliciete, gelogde uitzondering**:

```json
{
  "exception_by": "owner",
  "exception_reason": "string, min 20 karakters",
  "exception_at": "ISO-8601 timestamp",
  "gates_failed": ["G9"]
}
