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
agent detecteert grens
→ maakt issue aan met label "owner-ratification"
→ logt in provenance: { action, reason, required_decision }
→ pauzeert de betreffende taak
→ wacht op Owner-reactie


De organisatie mag **niet** een alternatieve route zoeken om de grens te omzeilen.

## 5. Owner-ratificatie: vorm

Een ratificatie is geldig wanneer:

1. Het als issue of PR in de repo staat.
2. Het gemarkeerd is met `owner-ratification`.
3. De Owner expliciet akkoord geeft (comment of merge).
4. De beslissing in de audit-keten is vastgelegd.

Stilzwijgende goedkeuring is **geen** ratificatie.

## 6. Uitzonderingen

Een uitzondering op deze grenzen is alleen geldig wanneer:

- de Owner deze expliciet ratificeert;
- de uitzondering een vervaldatum heeft;
- de uitzondering in `evolution_log.md` staat;
- de uitzondering niet in strijd is met de grondwet.

Een uitzondering op regel 1 (grondwet wijzigen) bestaat niet. De grondwet kan
alleen gewijzigd worden via de daarvoor bestemde procedure.

## 7. Handhaving

- De `Verifier` blokkeert wijzigingen die deze grenzen overschrijden.
- De `Audit Verifier` detecteert pogingen tot omzeiling.
- De `Quota Governor` voorkomt stille betaalde acties.
- De `Owner` is de enige die een grens kan verleggen.
