# CAPACITY_MODEL

**Status:** bindend. Wijziging vereist Owner-ratificatie.

## 1. Principe

Capaciteit is **eindig, gratis en extern bepaald**. De organisatie schaalt
binnen de som van gratis quota's en door de mens aangemaakte accounts. Ze
schaalt nooit door stilzwijgend betaalde middelen aan te schakelen.

> **Schaal = som van gratis quota's + menselijk aangemaakte accounts.**

## 2. De vijf schaal-assen

| As | Betekenis | Schaalmechanisme |
|---|---|---|
| **Scope** | modules → apps → projecten | dezelfde gates, grotere queue |
| **Expertise** | nieuwe rollen en kennis | rollen als code + knowledge graph |
| **Exploitatie** | deploy, support, incident, change | GitHub issues/PR's als proces |
| **Experiment** | R&D en validatie | sandbox + experiment registry |
| **Capaciteit** | doorvoer en paralleliteit | quota-pools + stateless workers |

## 3. Capaciteitsbronnen

Elke bron heeft een profiel:
{
"source": "github_actions",
"type": "minutes",
"free_quota": 2000,
"window": "month",
"accounts": 1,
"usable": 2000,
"reserved_for_gates": 500,
"available_for_work": 1500
}

De `Capacity Manager` (Fase 5) kan pas werken als deze profielen bestaan.
Tot die tijd beheert de Owner de profielen handmatig.

## 4. Reserveringen

Een deel van elke quota is gereserveerd voor kritieke functies:

| Functie | Reserve |
|---|---|
| Gates (verifier, chaos_qa, reviewer) | 25% |
| Audit en provenance | 10% |
| Compliance-monitoring | 10% |
| Noodfixes | 5% |

Alleen het resterende deel is beschikbaar voor regulier werk.

## 5. Schalen binnen de pool

De organisatie mag **binnen** de bestaande pool schalen:

- Meer taken parallel starten als er quota over is.
- Werk verdelen over meerdere gratis providers.
- Queue vertragen bij naderende uitputting.
- Degrade mode activeren bij 100% gebruik.

De organisatie mag **niet** zelfstandig:

- Nieuwe accounts aanmaken.
- Nieuwe gratis diensten activeren zonder Owner-ratificatie.
- Betaalde quota bijkopen.
- De reserveringen verlagen.

## 6. Schaalvraag aan de Owner

Wanneer de pool structureel te klein is:
agent detecteert structurele bottleneck
→ analyse: welke as? welke bron? welke ratio?
→ issue met label "capacity-request"
→ voorstel: { nieuwe bron, verwachte winst, risico }
→ wacht op Owner

De Owner kan:

- Een nieuw gratis account aanmaken en toevoegen aan de pool.
- Een nieuwe gratis dienst ratificeren.
- De reserveringen aanpassen (met reden).
- Een betaalde uitzondering ratificeren (met vervaldatum).

## 7. Prioritering bij schaarste

Wanneer de pool krap is, geldt deze volgorde:

1. **Gates** — verificatie mag nooit stilvallen.
2. **Audit en provenance** — bewijs mag nooit wegvallen.
3. **Compliance-monitoring** — regulatorisch risico.
4. **Noodfixes** — incidenten in productie.
5. **Regulier werk** — features, refactoring, R&D.

Binnen een categorie: FIFO, tenzij de queue anders beslist op basis van
expliciete criteria in de knowledge graph.

## 8. Degrade mode

Bij quota-druk of storing:

| Situatie | Actie |
|---|---|
| Rate limit bereikt | Wachten tot reset, queue behouden |
| Provider onbeschikbaar | Fallback naar volgende gratis provider |
| Alle providers onbeschikbaar | Queue pauzeren, issue aanmaken |
| Gratis tier verdwijnt | Adapter uitschakelen, alternatief voorstellen |
| Structurele schaarste | `capacity-request` issue aanmaken |

## 9. Meetbaarheid

De `Capacity Manager` rapporteert periodiek:

- Gebruik per bron per venster.
- Reserveringen: gepland vs. werkelijk.
- Doorvoer: taken per uur, per rol.
- Bottlenecks: welke as, welke bron.
- Trend: groeit de vraag sneller dan de pool?

Rapportage als issue met label `capacity-report`, niet als directe wijziging.

## 10. Wijziging

Wijzigen van dit model vereist Owner-ratificatie, vastgelegd in
`evolution_log.md`.
