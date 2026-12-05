# Wetenschappelijke Analyse: EcoPayroll (#79)

## 1. Theoretisch Kader en Fiscale-Energetische Synergie
Het EcoPayroll-framework overbrugt de traditionele kloof tussen Human Resources (HR) en operationeel energiebeheer in de Belgische context. In een economisch landschap gekenmerkt door hoge loonlasten en volatiele energietarieven (inclusief het capaciteitstarief voor kmo's en grote ondernemingen), introduceert EcoPayroll een gecekoppeld optimalisatiemodel.

Laten we het totale kostenoptimalisatieprobleem formuleren voor een onderneming met $N$ werknemers en $B$ gebouwen over een tijdshorizon $T$ (gediscretiseerd in kwartieren $t$).

De totale kostenfunctie $J$ wordt gedefinieerd als:

$$J = \sum_{i=1}^{N} \left( \text{BrutoLoon}_i - \text{RSZ}_{i} - \text{FietsVergoeding}_i - \text{EnergieBesparing}_i \right) + \sum_{j=1}^{B} \sum_{t=1}^{T} \left( P_{t} \cdot E_{j,t} + C_{\text{cap}} \cdot \max_{m \in \text{maand}} (P_{\text{kwartier}, j, m}) \right) - \sum_{i=1}^{N} \text{Premie}_{i}$$

Waarbij:
- $\text{RSZ}_i = 0.1307 \times \text{BrutoLoon}_i$ (wettelijke werknemersbijdrage volgens module `bereken_belastbaar_loon`).
- $\text{FietsVergoeding}_i = \min(\text{km}_i \times 0.35 \times \text{dagen}_i, \text{Plafond}_{\text{jaar}})$ (volgens `bereken_fietsvergoeding`).
- $P_t$ het dynamische elektriciteitstarief is (Belgische EPEX / TVR logica).
- $C_{\text{cap}}$ het capaciteitstarief is op basis van de maximale kwartierpiek per maand.

## 2. Wiskundige Formulering van het Eco-Loon
Voor een individuele werknemer wordt het **Eco-Loon** ($L_{\text{eco}}$) gedefinieerd als de effectieve netto-bestedingsruimte na verrekening van duurzaamheidsstimuli:

$$L_{\text{eco}} = \text{BrutoLoon} \times (1 - 0.1307) - \text{Bedrijfsvoorheffing} + \text{FietsVergoeding} + \frac{\text{EnergieBesparing}_{\text{woning}}}{12} + \frac{\text{Premie}_{\text{warmtepomp}}}{12}$$

De randvoorwaarde voor fiscale conformiteit dicteert dat $L_{\text{eco}} \geq L_{\text{netto, standard}}$ en dat geen negatieve besparingen of illegale nettolooninhoudingen plaatsvinden.

## 3. Algoritmische Complexiteit & Big-O Analyse
- **`bereken_eco_loon`**: $O(1)$ per werknemer aangezien alle fiscale en energetische berekeningen analytische formules zijn zonder iteratieveloops.
- **`optimaliseer_energie_budget`**: Beschikt over een worst-case complexiteit van $O(T \cdot \log T + Z_3(\text{constraints}))$ waarbij $T$ het aantal tijdstappen (kwartieren in een horizon van 24u of 7 dagen) is en $Z_3$ de SMT-solver complexiteit vertegenwoordigt voor het verifiëren van batterij-invarianten en piekverlaging.
- **`genereer_eco_factuur_overzicht`**: $O(N + B)$ voor het aggregeren van $N$ werknemersloonspecificaties en $B$ gebouwenfacturen inclusief IBAN-validatie ($O(1)$).

## 4. Formele Verificatie met Z3
Om te garanderen dat de optimalisaties nooit de Belgische wetgeving of fysieke batterijgrenzen schenden, worden de volgende SMT-restricties formeel geverifieerd:

1. **RSZ-invariant:** $\forall i: \text{RSZ}_i = 0.1307 \cdot \text{BrutoLoon}_i$
2. **Capaciteitsgrenzen:** $\forall j, t: 0 \leq P_{\text{kwartier}, j, t} \leq P_{\text{max}}$
3. **Batterij-invariante:** $\text{SoC}_{min} \leq \text{SoC}_t \leq \text{SoC}_{max}$
4. **Monotoniciteit van besparing:** $\text{EnergieBesparing} \geq 0$

## 5. Referenties
- Belgische Wetgeving Sociale Zekerheid (RSZ-wetboek 2026).
- VREG Methodologie Capaciteitstarief voor Ondernemingen.
- Z3 Theorem Prover Framework (Microsoft Research).


---
**ASC-Core Provenance:** Gegenereerd door `google/gemini-3.5-flash-lite` op `2026-12-05T12:04:34.128558+00:00` | SHA-256: `14977faa2f2b75150c123a8ecea87a6d91dcb950d8dd882f0770d248a600d656`
