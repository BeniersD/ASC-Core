# ASC-Core — Incident Response Plan (NIS2-conform)

**Versie**: 1.0.0
**Datum**: 2026-12-12
**Status**: Bindend.

## Scope

Dit plan dekt elk significant incident in de ASC-Core organisatie:
- Compromittering van API-keys of secrets
- Ongeautoriseerde toegang tot repositories of productie
- Datalekken (PII, CONFIDENTIAL, SENSITIVE)
- Kwaadaardige LLM-output die door de gates glipt
- Uitval van kritieke workflows (batch, compliance, security-audit)

## Classificatie

| Ernst | Definitie | Meldtermijn (NIS2) |
|---|---|---|
| **Kritiek** | Data-lek, key-compromis, productie-down | 24 uur |
| **Hoog** | Verdachte activiteit, gedeeltelijke uitval | 72 uur |
| **Midden** | Geïsoleerde failure, geen data-impact | 7 dagen (intern) |
| **Laag** | Individuele module-failure | Direct in audit |

## Detectie

| Bron | Frequentie | Wat het detecteert |
|---|---|---|
| `08_security_audit.yml` | Nightly | Bandit, Ruff, Mypy, pip-audit, gitleaks |
| `compliance.yml` | Elke push/PR | Audit-keten, placeholders, secrets |
| `audit_verifier.py` | Elke batch + nightly | Gaten in de hash-keten |
| `metrics/reputation.json` | Continu | Falende providers, rate-limits |
| GitHub Security Advisories | Continu | Gerapporteerde kwetsbaarheden |

## Response-flow

**Stap 1 — Detectie en triage (0-1 uur)**
- Bepaal ernst (Kritiek/Hoog/Midden/Laag)
- Open een privé GitHub Security Advisory
- Noteer: wat, wanneer, welke systemen, welke data

**Stap 2 — Containment (1-4 uur, kritiek: 1 uur)**
- Kritiek: trek alle API-keys in, zet workflows stil, blokkeer push naar main
- Hoog: trek de gecompromitteerde key in, isoleer de workflow
- Midden/Laag: ga door, monitor

**Stap 3 — Eradicatie (4-24 uur)**
- Fix de oorzaak
- Roteer alle betrokken secrets
- Patch de vulnerability

**Stap 4 — Herstel (24-72 uur)**
- Herstart de workflows
- Verifieer dat de audit-keten intact is
- Update `metrics/` en `provenance/archive/`

**Stap 5 — Meldplicht (binnen 24/72 uur)**
- **NIS2**: meld bij CSIRT (België: cert.be) binnen 24 uur na detectie
- **GDPR Art. 33**: meld bij AP (Autoriteit Persoonsgegevens) binnen 72 uur
- **AI Act**: meld bij de markttoezichthouder als het een high-risk systeem betreft

**Stap 6 — Post-mortem (binnen 7 dagen)**
- Schrijf een `INCIDENT_YYYYMMDD.md` in `provenance/incidents/`
- Wat ging er mis, wat werkte, wat moet beter
- Update dit plan en `COMPLIANCE.md` indien nodig

## Contacten

| Rol | Contact |
|---|---|
| **Owner** | via GitHub Security Advisory |
| **CSIRT België** | cert.be |
| **AP (GDPR)** | autoriteitpersoonsgegevens.nl |
| **AI Act toezichthouder** | (nader te bepalen per EU-lidstaat) |

## Bewijs

Alle incidenten worden gelogd in `provenance/incidents/`:
- `INCIDENT_YYYYMMDD_HHMM.md` — het incident-rapport
- `INCIDENT_YYYYMMDD_HHMM_evidence.json` — technische bewijzen (logs, hashes)
- Bewaartermijn: 7 jaar (NIS2)

## Oefening

Elk kwartaal een **tabletop exercise**:
- Simuleer een key-lek
- Doorloop de response-flow
- Update het plan

Eerste oefening: **2027-03-31**.
