# ASC-Core — Human Oversight Protocol (AI Act Art. 14)

**Versie**: 1.0.0
**Datum**: 2026-12-12
**Status**: Bindend.

## Doel

Dit protocol beschrijft **wanneer een mens moet ingrijpen** in het autonome besluitvormingsproces van ASC-Core. Het voldoet aan AI Act Art. 14 (menselijk toezicht) en GDPR Art. 22 (geautomatiseerde besluitvorming).

## De rol van de Owner

De Owner is **grondwetgever, niet controleur**. Concreet:

| Actie | Frequentie | Wie |
|---|---|---|
| **Grondwet wijzigen** | Eenmalig + zeldzame revisies | Owner |
| **Richting geven** (issues, epics) | Per project | Owner |
| **Voorstellen ratificeren** (rollen, grote wijzigingen) | Per proposal | Owner |
| **Incident-escalatie afhandelen** | Bij kritiek/hoog incident | Owner |
| **Uitzonderingen op gates** | Bij reject ondanks bewijs | Owner |

**Niet**:
- Elke module goedkeuren (dat doen de gates)
- Elke batch-run bekijken (dat doet de observer)
- Elke LLM-call controleren (dat doet de audit)

## Wanneer moet een mens ingrijpen?

### Verplicht (hard)

| Trigger | Escalatie naar | Termijn |
|---|---|---|
| **NIS2-incident** (kritiek/hoog) | Owner | 1 uur |
| **GDPR-datalek** (PII/SENSITIVE) | Owner | 1 uur |
| **Key-compromis** | Owner | 1 uur |
| **AI-systeem met rechtsgevolg** (bijv. fiscale berekening) | Owner | Vóór publicatie |
| **Nieuwe rol of grondwet-wijziging** | Owner | Vóór toepassing |
| **Uitzondering op een gate** | Owner | Vóór merge |

### Optioneel (soft)

| Trigger | Escalatie naar | Termijn |
|---|---|---|
| Spec_refiner na 5 generaties zonder succes | PM | 24 uur |
| Module met 3× dezelfde G9-failure | Owner (ter info) | 7 dagen |
| Ongebruikelijke LLM-output (3× zelfde fout) | Owner (ter info) | 7 dagen |
| Batch-duur >2× normaal | Owner (ter info) | 24 uur |

## De AI Act-classificatie

**Wat is ASC-Core?**

ASC-Core is een **AI-systeem** in de zin van AI Act Art. 3(1). Het genereert, beoordeelt en publiceert code en documentatie.

**Is het high-risk (Annex III)?**

Mogelijk, afhankelijk van de toepassing:
- **Fiscale berekeningen** (loon, BTW, vakantiegeld) → **mogelijk high-risk** (raakt financiële besluitvorming)
- **Energie-optimalisatie** (capaciteitstarief, batterij) → **mogelijk high-risk** (raakt energievoorziening)
- **HR-modules** (RRN, IBAN) → **mogelijk high-risk** (raakt identificatie)

**Conformiteitsbeoordeling**: vereist vóór productie als high-risk. Zie `AI_ACT_CONFORMITY.md` (Fase 3).

## Menselijk toezicht in de praktijk

**Bij een module die door alle gates komt**:
- Geen menselijke tussenkomst nodig
- Audit is het bewijs
- Owner kan achteraf reviewen via `provenance/archive/`

**Bij een module die reject is**:
- Regel 9: recht om te falen
- Audit wordt gearchiveerd
- Owner kan escalatie afhandelen als PM dat vraagt

**Bij een module met rechtsgevolg** (fiscaal, energie, HR):
- Owner moet **expliciet goedkeuren** vóór publicatie
- Dit is de AI Act Art. 14-eis
- Goedkeuring wordt gelogd in `provenance/exceptions/`

## De "human-in-the-loop" voor high-risk

| Module-type | Human-in-the-loop |
|---|---|
| Algemene utils | ❌ Niet nodig (gates voldoende) |
| Fiscale berekeningen | ✅ Verplicht (Owner) |
| Energie-optimalisatie | ✅ Verplicht (Owner) |
| HR/identificatie | ✅ Verplicht (Owner) |
| Experimenteel (S3) | ❌ Niet nodig |

## Evaluatie

Dit protocol wordt jaarlijks geëvalueerd en bijgewerkt op basis van:
- Nieuwe AI Act-richtsnoeren
- Nieuwe GDPR-uitspraken
- Incidenten en post-mortems
