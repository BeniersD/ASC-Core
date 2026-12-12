# ASC-Core — Handoff voor nieuwe chats/medewerkers

**Versie**: 2.0.0
**Datum**: 2026-12-12

## Verplichte literatuur (in deze volgorde)

1. CONSTITUTION.md — de 9 regels (wat mag niet)
2. PRINCIPLES.md — de 8 principes (hoe het moet werken)
3. COMPLIANCE.md — de checklist (waaraan nieuwe code moet voldoen)
4. SECURITY.md — responsible disclosure, key-rotatie
5. DATA_CLASSIFICATION.md — welke data naar welke provider
6. BASELINE.md — huidige staat + volgende stappen

## Compliance is niet optioneel

Elke nieuwe module, rol of workflow moet voldoen aan COMPLIANCE.md.
De CI-gate compliance.yml blokkeert PR's die niet voldoen.

Voor een nieuwe chat: lees COMPLIANCE.md voordat je iets bouwt.

## Snelle start

Voer uit in de terminal: git status --short
Dan: git pull --rebase origin main
Dan: python3 -m factory.infra.audit_verifier

## Werkwijze

- Cookbook-stijl: kleine blokken, verificatie na elke stap
- Eerlijkheid: als iets niet werkt, zeg het direct
- Compliance first: bij twijfel, COMPLIANCE.md raadplegen

## Regelgevende kaders

- GDPR: fundering aanwezig (DATA_CLASSIFICATION.md)
- EU AI Act: fundering aanwezig, AI_ACT_CONFORMITY.md gepland
- NIS2: fundering aanwezig, INCIDENT_RESPONSE.md gepland
- CRA: ontbreekt, SBOM gepland
- ISO 42001: ontbreekt, AIMS gepland

Zie BASELINE.md voor de volledige staat.
