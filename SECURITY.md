# ASC-Core — Security Policy

**Versie**: 1.0.0
**Datum**: 2026-12-12
**Status**: Bindend voor alle code, rollen en workflows.

## Responsible Disclosure
Meld via GitHub Security Advisories (privé). Reactietijd: 48u bevestiging, 5d analyse, 30d fix (kritiek: 7d).

## API-key-rotatie
| Key | Rotatie | Verantwoordelijke |
|---|---|---|
| GROQ_API_KEY | 90 dagen | Owner |
| GEMINI_API_KEY | 90 dagen | Owner |
| OPENROUTER_API_KEY | 90 dagen | Owner |
| ANTHROPIC_API_KEY | 90 dagen | Owner |
| MISTRAL_API_KEY | 90 dagen | Owner |
| HF_TOKEN | 90 dagen | Owner |
| GH_TOKEN | 30 dagen (auto) | GitHub |

Bij vermoeden van compromittering: direct intrekken, nieuwe key, audit-log controleren, incident melden.

## Verboden praktijken
1. Geen secrets in code — alleen via GitHub Secrets
2. Geen `eval()`/`exec()` op niet-gesandboxte input (Regel 4)
3. Geen `subprocess` met `shell=True`
4. Geen directe push naar `main` zonder CI
5. Geen logging van API-keys, tokens, of volledige prompts met PII

## Sandbox-grenzen
Blokkeert: netwerk, oneindige loops (timeout), oneindig geheugen (RLIMIT_AS).
Blokkeert NIET: seccomp, namespaces, AppArmor (vereist container). Mitigatie: alleen vertrouwde LLM-providers.

## Security gates
| Gate | Wanneer | Faalt bij |
|---|---|---|
| Bandit | Elke module (G3) | Middel/hoge severity |
| Ruff | Elke module (G5) | Security-regels |
| Mypy | Elke module (G4) | Type-conflicten |
| pip-audit | Nightly + PR | Bekende CVE |
| Secret-scan | Elke push | Gecommitte key |
| CODEOWNERS | PR naar main | Geen review |
