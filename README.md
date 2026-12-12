# ASC — Autonomous Software Company

## Mission

Build a model-independent, cloud-native AI ecosystem
capable of autonomous software engineering, scientific
research, technological innovation and continuous improvement.

## Core Objectives

1. Autonomous software development.
2. Multi-model AI intelligence.
3. Scientific research and knowledge discovery.
4. Innovation and product development.
5. Automated quality assurance.
6. Secure and responsible AI operations.

## Architecture Principles

- Cloud-first.
- Zero-cost infrastructure as initial target.
- Model-independent architecture.
- Open-source first.
- Modular and extensible.
- Security by design.
- Human oversight for critical decisions.
- Reproducible scientific research.
- Verifiable sources and references.

## Technology Baseline

- Python
- GitHub
- Cloudflare
- PostgreSQL
- Open-source AI models
- Automated testing
- API-based model integration

## Governance

All development must follow documented architecture,
security policies and quality standards.

No autonomous agent may independently modify
production infrastructure or expose confidential data.

## Compliance & Security

Deze repository is **niet** zomaar een software-project. Het is een autonome organisatie die moet voldoen aan de strengste regelgevende kaders. Drie documenten zijn bindend:

| Document | Wat het regelt |
|---|---|
| **`CONSTITUTION.md`** | De 9 regels — wat mag niet |
| **`PRINCIPLES.md`** | De 8 principes — hoe het moet werken |
| **`COMPLIANCE.md`** | De checklist — waaraan elke nieuwe module/rol/workflow moet voldoen |

### Regelgevende kaders

| Kader | Status | Document |
|---|---|---|
| GDPR (2016/679) | 🟡 Fundering | `DATA_CLASSIFICATION.md` |
| EU AI Act (2024/1689) | 🟡 Fundering | `AI_ACT_CONFORMITY.md` (gepland) |
| NIS2 (2022/2555) | 🟡 Fundering | `INCIDENT_RESPONSE.md` (gepland) |
| CRA (Cyber Resilience Act) | 🔴 Ontbreekt | SBOM (gepland) |
| ISO/IEC 42001 | 🔴 Ontbreekt | AIMS (gepland) |

### Security

- **`SECURITY.md`** — responsible disclosure, key-rotatie, incident-response
- **`DATA_CLASSIFICATION.md`** — welke data naar welke LLM-provider mag
- **CI-gates** — `compliance.yml`, `08_security_audit.yml` (pip-audit hard, gitleaks, audit-verifier)

### Belangrijk voor nieuwe bijdragers

Lees **`COMPLIANCE.md`** voordat je een nieuwe module, rol of workflow bouwt. De CI blokkeert PR's die niet voldoen.

---

## Project Status

Phase 1: Foundation and Cloud Architecture.
