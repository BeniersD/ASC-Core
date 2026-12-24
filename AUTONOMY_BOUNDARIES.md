# AUTONOMY_BOUNDARIES

**Status:** bindend. Wijziging vereist Owner-ratificatie.

## 1. Principe

De organisatie runt de interne machine binnen de grondwet. De mens beslist over
**de grens met de buitenwereld** en over **wijzigingen van de grondwet**.

> **Autonoom in uitvoering, nooit autonoom in externe verplichtingen.**

## 2. Wat de organisatie NOOIT zelfstandig mag doen

Deze lijst is uitputtend. Toevoeging vereist Owner-ratificatie.

| # | Verboden actie | Waarom |
|---|---|---|
| 1 | De grondwet wijzigen | De grondwet is de bron van alle autonomie |
| 2 | API-keys aanmaken of roteren | Externe identiteit en aansprakelijkheid |
| 3 | Nieuwe externe platformen opzetten | Externe verplichting (ToS, DPA) |
| 4 | Contracten tekenen | Juridische binding |
| 5 | Klanten accepteren of betalingen starten | Financiële en juridische binding |
| 6 | Productie-deploy buiten de gates om | Omzeilt de verificatieketen |
| 7 | Audit-keten, provenance of security-grenzen aanpassen | Ondermijnt het bewijs |
| 8 | Rollen toevoegen boven `max_roles` zonder ratificatie | Capaciteits- en scope-beheersing |
| 9 | Budgetten overschrijden buiten de Cost Governor | Zero-paid-dependency |
| 10 | Betaalde upgrade van een gratis dienst activeren | In strijd met FREE_TIER_POLICY |
| 11 | Kwaliteitsdrempels verlagen | Grondwet regel 2: geen goalpost-moving |
| 12 | `continue-on-error` toevoegen aan een PASS/FAIL-gate | Grondwet regel 6 |
| 13 | `git merge -X theirs` of `-X ours` gebruiken | Grondwet regel 7 |
| 14 | Externe samenwerking starten | Externe verplichting |

## 3. Wat de organisatie WEL zelfstandig mag doen

Binnen de grondwet, binnen quota, binnen `max_roles`, binnen bestaande gates:

| # | Toegestane actie |
|---|---|
| 1 | Modules genereren, verifiëren en testen in de sandbox |
| 2 | Laag-risico auto-fixes binnen gestelde grenzen |
| 3 | Compliance signaleren en voorstellen doen als issues |
| 4 | Rollen aanpassen binnen bestaande `max_roles` en budgetten |
| 5 | Patronen detecteren, leren en interne rapporten opstellen |
| 6 | Specificaties verfijnen en repareren |
| 7 | Kennisgraph bijwerken met eigen resultaten |
| 8 | Queue-items prioriteren binnen het huidige project |
| 9 | Degrade mode activeren bij quota-druk |
| 10 | Issues aanmaken voor de Owner bij blokkades |

## 4. Escalatieladder

Wanneer een actie buiten de autonomie valt:
