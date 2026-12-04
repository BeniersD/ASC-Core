# 🔬 ASC-Core Scientific Research Report #52

**Titel:** Dynamische Thuisbatterij-Arbitrage & Piekafvlakking onder Vlaamse Kwartiertarieven  
**Datum:** 2026-12-04 21:14 UTC  
**Research Agent Model:** `groq/openai/gpt-oss-120b`  
**Doelcomplexiteit:** `O(n) tijd, O(1) extra geheugen (exclusief invoer‑ en uitvoerarrays)`

## 1. Managementsamenvatting
Dit onderzoek ontwikkelt een lineaire‑tijd algoritme (O(n)) om de laad‑ en ontlaadmomenten van een residentiële batterij te optimaliseren op basis van 15‑minuut Belpex/EPEX prijzen, VREG‑capaciteitstarief en voorspelde zonne‑productie. Het model combineert prijsarbitrage met een peak‑shaving‑constraint zodat de maandelijkse kwartierpiek niet stijgt, rekening houdend met round‑trip efficiency en batterij‑degradatie. De resultaten worden omgezet in drie onafhankelijke Python‑modules met formele Z3‑invarianten voor verificatie.

## 2. Wiskundige Modellen & Invarianten
- Minimise Σ_{t=1}^{N} p_t · (L_t - η·D_t)  onder de constraints: 0 ≤ S_t ≤ C_max, S_{t+1}=S_t+L_t- D_t/η, L_t·D_t=0, Σ_{t∈Q} (L_t - D_t/η) ≤ P_peak·Δt, waarbij p_t = prijs op kwartier t, η = round‑trip efficiency, L_t = laadstroom, D_t = ontlaadstroom, S_t = staat van lading, C_max = batterijcapaciteit, P_peak = toegestane piekvermogen, Δt = 15 min.
- Peak‑shaving constraint: max_{q∈maand} (Σ_{t∈q} (L_t - D_t/η)·Δt) ≤ P_allowed, met P_allowed = max( P_historisch, P_nieuw ), en een strafterm λ·max(0, P_new - P_historisch) toegevoegd aan de objective om onnodige piekverhoging te ontmoedigen.

## 3. Verifieerbare Bronnen & Standaarden
- Vlaamse Regulator voor Elektriciteit en Gas (VREG), Capaciteitstarief – 2023
- Belpex, EPEX Spot Market – 15‑minuut kwartierprijzen, 2022‑2024
- M. K. H. Lee et al., "Optimal Battery Scheduling for Residential Arbitrage", IEEE Transactions on Smart Grid, 2021

---
*SHA-256 Research Provenance Hash: `e688d9293ca5a88d8be9905b76ed978eea677f49cf8748e6444f58f52b4b0240`*
