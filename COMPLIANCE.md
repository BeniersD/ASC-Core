# ASC-Core — Compliance Checklist (bindend voor alle nieuwe code)

**Versie**: 1.0.0
**Datum**: 2026-12-12
**Status**: Bindend. Elke nieuwe module, rol, workflow, of datastroom moet hieraan voldoen.

## Voor elke nieuwe module (src/)

- [ ] Heeft een spec in `specs/` met `criticality_tier`
- [ ] Heeft minimaal 4 echte assertions (geen placeholders)
- [ ] Heeft een audit in `provenance/archive/`
- [ ] Geen PII in de code (geen hardcoded namen, IBANs, RRNs, e-mails)
- [ ] Geen netwerk-calls (sandbox blokkeert ze)
- [ ] Geen `eval()`, `exec()`, `os.system()`, `shell=True`
- [ ] Geen logging van gevoelige data

## Voor elke nieuwe rol (factory/roles/)

- [ ] Erft van `Role` (`factory/roles/base.py`)
- [ ] Heeft één verantwoordelijkheid
- [ ] Geeft rijke `Feedback` bij falen (gate_id + reason + detail + suggestion)
- [ ] Logt naar audit (via `convergeer` of eigen audit-schrijver)
- [ ] Geen directe filesystem-toegang buiten `src/`, `specs/`, `provenance/`, `metrics/`
- [ ] Geen directe LLM-calls zonder `vraag_ai_met_failover`

## Voor elke nieuwe workflow (.github/workflows/)

- [ ] `author_association` check bij `issues:`-trigger (Regel 8)
- [ ] Geen `continue-on-error` op PASS/FAIL-gates (Regel 6)
- [ ] Geen `-X theirs` of `-X ours` (Regel 7)
- [ ] Retry-loop op commit/push (voorkomt race)
- [ ] Secrets via GitHub Secrets (nooit in code)
- [ ] `PYTHONUNBUFFERED: '1'` voor live output

## Voor elke nieuwe datastroom

- [ ] Data geclassificeerd (PUBLIC/INTERNAL/CONFIDENTIAL/PII/SENSITIVE)
- [ ] Provider gekozen volgens `DATA_CLASSIFICATION.md`
- [ ] PII alleen naar GDPR-safe providers
- [ ] Geen logging van PII
- [ ] Bewaartermijn vastgelegd

## Voor elke nieuwe dependency

- [ ] Exacte versie + hash in `requirements.txt`
- [ ] `pip-audit` slaagt
- [ ] Owner-goedkeuring
- [ ] SBOM bijgewerkt

## Regelgevende kaders

| Kader | Status | Document |
|---|---|---|
| GDPR (2016/679) | 🟡 Fundering | `DATA_CLASSIFICATION.md` |
| EU AI Act (2024/1689) | 🟡 Fundering | `AI_ACT_CONFORMITY.md` (Fase 3) |
| NIS2 (2022/2555) | 🟡 Fundering | `INCIDENT_RESPONSE.md` (Fase 2) |
| CRA (Cyber Resilience Act) | 🔴 Ontbreekt | SBOM (Fase 2) |
| ISO/IEC 42001 | 🔴 Ontbreekt | AIMS (Fase 3) |

🟢 = volledig · 🟡 = fundering aanwezig · 🔴 = ontbreekt

## Handhaving

- De CI-workflow `compliance.yml` checkt deze checklist bij elke PR
- Nieuwe code die niet voldoet: PR wordt geblokkeerd
- Uitzonderingen: alleen Owner, gelogd in `provenance/exceptions/`
