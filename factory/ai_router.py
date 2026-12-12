"""
ASC-Core — Intelligente AI Router (v2.0)

Strategie:
- Taak-type bepaalt welke modellen in aanmerking komen
- Reputatie, latency en rate-limit bepalen de volgorde
- Binnen een provider: probeer alle geschikte modellen (rotatie bij 429)
- Fallback naar volgende provider bij falen
- Alle keys die aanwezig zijn doen mee; geen kunstmatige filter
- GDPR-safe is optioneel (parameter), niet default

Backwards-compatibel met bestaande aanroepen:
  vraag_ai_met_failover(prompt, voorkeur_shufflen=True)
"""
from __future__ import annotations

import json
import os
import time
import urllib.request

from factory.ai_providers.config import PROVIDERS, ProviderSpec, TaskType
from factory.ai_providers.selector import Candidate, select_candidates
from factory.ai_providers.telemetry import telemetry

# Circuit breaker: skip provider na N fails in deze sessie
_FAIL_COUNT: dict[str, int] = {}
_FAIL_THRESHOLD = 3



def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


# ---------- Provider-specifieke callers ----------

def _post_json(url: str, headers: dict, body: dict, timeout: float) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _call_groq(model: str, prompt: str, timeout: float) -> str:
    key = os.environ["GROQ_API_KEY"].strip()
    data = _post_json(
        "https://api.groq.com/openai/v1/chat/completions",
        {"Authorization": f"Bearer {key}"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.1},
        timeout,
    )
    return data["choices"][0]["message"]["content"]


def _call_gemini(model: str, prompt: str, timeout: float) -> str:
    from google import genai
    from google.genai import types
    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"].strip(),
        http_options=types.HttpOptions(timeout=int(timeout * 1000)),
    )
    resp = client.models.generate_content(model=model, contents=prompt)
    return resp.text


def _call_claude(model: str, prompt: str, timeout: float) -> str:
    import anthropic
    client = anthropic.Anthropic(
        api_key=os.environ["ANTHROPIC_API_KEY"].strip(),
        timeout=timeout,
    )
    resp = client.messages.create(
        model=model, max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.content[0].text


def _call_mistral(model: str, prompt: str, timeout: float) -> str:
    key = os.environ["MISTRAL_API_KEY"].strip()
    data = _post_json(
        "https://api.mistral.ai/v1/chat/completions",
        {"Authorization": f"Bearer {key}"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.1},
        timeout,
    )
    return data["choices"][0]["message"]["content"]


def _call_cerebras(model: str, prompt: str, timeout: float) -> str:
    key = os.environ["CEREBRAS_API_KEY"].strip()
    data = _post_json(
        "https://api.cerebras.ai/v1/chat/completions",
        {"Authorization": f"Bearer {key}"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.1},
        timeout,
    )
    return data["choices"][0]["message"]["content"]


def _call_openrouter(model: str, prompt: str, timeout: float) -> str:
    key = os.environ["OPENROUTER_API_KEY"].strip()
    data = _post_json(
        "https://openrouter.ai/api/v1/chat/completions",
        {"Authorization": f"Bearer {key}", "HTTP-Referer": "https://github.com/BeniersD/ASC-Core",
         "X-Title": "ASC-Core"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.1},
        timeout,
    )
    return data["choices"][0]["message"]["content"]


def _call_github(model: str, prompt: str, timeout: float) -> str:
    token = (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or "").strip()
    data = _post_json(
        "https://models.inference.ai.azure.com/chat/completions",
        {"Authorization": f"Bearer {token}"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.1},
        timeout,
    )
    return data["choices"][0]["message"]["content"]


def _call_huggingface(model: str, prompt: str, timeout: float) -> str:
    token = os.environ["HF_TOKEN"].strip()
    data = _post_json(
        "https://api-inference.huggingface.co/v1/chat/completions",
        {"Authorization": f"Bearer {token}"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.1},
        timeout,
    )
    return data["choices"][0]["message"]["content"]


def _call_zhipu(model: str, prompt: str, timeout: float) -> str:
    key = os.environ["ZHIPU_API_KEY"].strip()
    data = _post_json(
        "https://open.bigmodel.cn/api/paas/v4/chat/completions",
        {"Authorization": f"Bearer {key}"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.1},
        timeout,
    )
    return data["choices"][0]["message"]["content"]


def _call_siliconflow(model: str, prompt: str, timeout: float) -> str:
    key = os.environ["SILICONFLOW_API_KEY"].strip()
    data = _post_json(
        "https://api.siliconflow.cn/v1/chat/completions",
        {"Authorization": f"Bearer {key}"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0.1},
        timeout,
    )
    return data["choices"][0]["message"]["content"]


_CALLERS = {
    "groq": _call_groq,
    "gemini": _call_gemini,
    "claude": _call_claude,
    "mistral": _call_mistral,
    "cerebras": _call_cerebras,
    "openrouter": _call_openrouter,
    "github": _call_github,
    "huggingface": _call_huggingface,
    "zhipu": _call_zhipu,
    "siliconflow": _call_siliconflow,
}


# ---------- Hoofd-API ----------

def vraag_ai_met_failover(
    prompt: str,
    voorkeur_shufflen: bool = True,  # legacy; nu altijd True
    exclude_providers: set[str] | None = None,
    task_type: TaskType | str = TaskType.GENERAL,
    prefer: str | None = None,
    require_gdpr_safe: bool = False,
    timeout_seconds: float = 30.0,
) -> tuple[str, str]:
    """
    Vraagt een AI om een antwoord, met failover over providers en modellen.

    Returns: (answer_text, "provider/model")
    Raises RuntimeError als geen enkele provider een antwoord gaf.
    """
    if isinstance(task_type, str):
        task_type = TaskType(task_type)

    exclude = set(exclude_providers or set())
    candidates = select_candidates(
        task_type,
        exclude=exclude,
        prefer=prefer,
        require_gdpr_safe=require_gdpr_safe,
    )

    if not candidates:
        raise RuntimeError(
            f"Geen kandidaten voor task_type={task_type.value}, "
            f"exclude={exclude}, gdpr_required={require_gdpr_safe}. "
            f"Controleer of minstens één API-key aanwezig is."
        )

    estimated_tokens = _estimate_tokens(prompt)
    last_error = ""

    for candidate in candidates:
        provider = candidate.provider
        spec = candidate.spec
        caller = _CALLERS.get(provider)
        if caller is None:
            continue
        if _FAIL_COUNT.get(provider, 0) >= _FAIL_THRESHOLD:
            print(f"[Circuit Breaker] {provider} overgeslagen na {_FAIL_COUNT[provider]} fails")
            continue

        # Model-rotatie binnen deze provider
        for model in candidate.models:
            started = time.perf_counter()
            try:
                answer = caller(model, prompt, timeout_seconds)
                latency_ms = (time.perf_counter() - started) * 1000.0

                if not answer or not answer.strip():
                    raise RuntimeError("leeg antwoord")

                telemetry.consume(provider, estimated_tokens)
                telemetry.record(provider, task_type.value, success=True)
                telemetry.log_call(
                    provider, model, task_type.value,
                    latency_ms, success=True, estimated_tokens=estimated_tokens,
                )
                return answer.strip(), f"{provider}/{model}"

            except Exception as e:
                latency_ms = (time.perf_counter() - started) * 1000.0
                err = str(e)
                last_error = f"{provider}/{model}: {err[:200]}"

                # 429 of rate limit → cooldown, probeer volgend model
                is_rate_limit = any(s in err.lower() for s in
                                    ("429", "rate limit", "too many requests", "quota exceeded"))
                # 401/403 → key ongeldig, stop met deze provider
                is_auth = any(s in err for s in ("401", "403", "Unauthorized", "Forbidden"))

                telemetry.record(provider, task_type.value, success=False)
                telemetry.log_call(
                    provider, model, task_type.value,
                    latency_ms, success=False, error=err,
                )
                _FAIL_COUNT[provider] = _FAIL_COUNT.get(provider, 0) + 1

                if is_auth:
                    telemetry.set_cooldown(provider, 3600.0)  # 1 uur rust
                    break  # ga naar volgende provider

                if is_rate_limit:
                    telemetry.set_cooldown(provider, 60.0)
                    # probeer volgend model binnen deze provider
                    continue

                # Andere fout: probeer volgend model
                continue

    raise RuntimeError(
        f"Alle providers uitgeput voor task_type={task_type.value}. "
        f"Laatste fout: {last_error}"
    )


if __name__ == "__main__":
    print("=== AI-router rooktest (geen API-calls) ===")
    available = [n for n, s in PROVIDERS.items() if os.environ.get(s.env_key, "").strip()]
    print(f"Providers met key: {available or '(geen)'}")
    for tt in TaskType:
        cands = select_candidates(tt)
        top = cands[0].provider if cands else "(geen)"
        print(f"  {tt.value:18s} → top: {top:12s}  ({len(cands)} kandidaten)")
