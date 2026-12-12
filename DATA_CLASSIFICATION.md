# ASC-Core — Data Classification & Provider Policy

**Versie**: 1.0.0
**Datum**: 2026-12-12
**Status**: Bindend. Bepaalt welke data naar welke LLM-provider mag.

## Data-classificatie
| Klasse | Definitie |
|---|---|
| PUBLIC | Openbaar, geen risico |
| INTERNAL | Intern gebruik, laag risico |
| CONFIDENTIAL | Bedrijfsgeheim |
| PII | Persoonsgegevens (GDPR Art. 4) |
| SENSITIVE | Bijzondere categorieën (GDPR Art. 9) |

## Provider-matrix
| Provider | GDPR-safe | DPA | Toegestane data |
|---|---|---|---|
| Gemini | ✅ EU | ✅ | PUBLIC, INTERNAL, PII |
| Mistral | ✅ EU | ✅ | PUBLIC, INTERNAL, PII |
| Claude | ✅ | ✅ | PUBLIC, INTERNAL, PII |
| Groq | ⚠️ VS | ⚠️ | PUBLIC, INTERNAL |
| OpenRouter | ⚠️ VS | ⚠️ | PUBLIC, INTERNAL |
| Cerebras | ⚠️ VS | ⚠️ | PUBLIC, INTERNAL |
| GitHub Models | ✅ | ✅ | PUBLIC, INTERNAL |
| HuggingFace | ✅ EU | ✅ | PUBLIC, INTERNAL |
| Zhipu | ❌ | ❌ | PUBLIC only |
| SiliconFlow | ❌ | ❌ | PUBLIC only |

## Vuistregels
1. PII alleen naar providers met DPA (Gemini, Mistral, Claude, GitHub, HuggingFace)
2. RRN, IBAN, EAN zijn PII → nooit naar Groq/OpenRouter/Cerebras zonder DPA
3. API-keys zijn CONFIDENTIAL → nooit naar een LLM
4. Health, etniciteit, religie (SENSITIVE) → nooit naar een LLM
5. Bij twijfel: `require_gdpr_safe=True` in `vraag_ai_met_failover`

## Bewaartermijn
| Data | Bewaartermijn |
|---|---|
| Audits (provenance/archive/) | 7 jaar |
| LLM-logs (metrics/ai_calls.jsonl) | 90 dagen |
| Batch-metrics | 2 jaar |
| Specs | Onbeperkt |
| PII in prompts | Nooit loggen |

## Recht op vergetelheid (GDPR Art. 17)
Bij verwijderingsverzoek: PII uit actieve data, tombstone-record in `provenance/tombstones/`, audit-keten behouden.
