# FREE_TIER_POLICY

**Status:** bindend. Wijziging vereist Owner-ratificatie (zie `AUTONOMY_BOUNDARIES.md`).

## 1. Principe

ASC-Core is **zero-paid-dependency by default**. De organisatie gebruikt uitsluitend
gratis platformen en gratis diensten (GitHub Free, gratis AI-providers, gratis
hosting, gratis opslag). Structurele afhankelijkheid van een betaalde dienst is
verboden.

## 2. Toegestane middelen

| Categorie | Toegestaan | Voorbeeld |
|---|---|---|
| Code & audit | GitHub Free | repo, issues, PR's, Actions, Projects |
| AI-providers | gratis tier | gratis modellen met rate limit |
| Opslag | gratis tier | GitHub Releases, gratis object storage |
| Hosting | gratis tier | static hosting, gratis serverless |
| Monitoring | gratis tier | gratis uptime/error tracking |
| Kennis | open access | arXiv, EUR-Lex, officiële regelgevingssites |

## 3. Verboden

- Betaalde API's als structurele afhankelijkheid.
- Betaalde cloud-resources (VM's, databases, queues) zonder Owner-ratificatie.
- Automatisch upgraden van een free tier naar een betaald plan.
- Betaalde fallback-providers zonder expliciete Owner-beslissing.
- Betaalde monitoring of betaalde CI-minuten als vast onderdeel van de pipeline.

## 4. Quota-governance

Elke externe dienst heeft een **adapter** en een **quota-profiel**:
