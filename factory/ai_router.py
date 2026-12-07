import os
import time
import random
import json
import urllib.request
from groq import Groq
from google import genai
from openrouter import OpenRouter
import anthropic
import socket
socket.setdefaulttimeout(30)

UITGESCHAKELDE_AANBIEDERS = set()

def is_definitieve_krediet_fout(fout_tekst: str) -> bool:
    t = fout_tekst.lower()
    if "429" in t or "rate limit" in t or "tokens per minute" in t or "request too large" in t:
        return False
    indicatoren = ["401", "402", "403", "quota", "credit", "balance", "insufficient", "invalid"]
    return any(woord in t for woord in indicatoren)

def _roep_pollinations(prompt: str) -> tuple[str, str]:
    req = urllib.request.Request(
        "https://pollinations.ai",
        data=json.dumps({
            "model": "qwen-coder",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.15
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"], "pollinations/qwen-coder"

def _roep_openai_compatibel(url: str, api_key: str, modellen: list[str], prefix: str, prompt: str) -> tuple[str, str]:
    if not api_key:
        raise RuntimeError(f"401 Geen API key voor {prefix}")
    laatste = ""
    for model in modellen:
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps({
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.15
                }).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"], f"{prefix}/{model}"
        except Exception as e:
            laatste = str(e)
            continue
    raise RuntimeError(laatste)

def _roep_mistral(prompt: str) -> tuple[str, str]:
    key = os.environ.get("MISTRAL_API_KEY", "").strip()
    return _roep_openai_compatibel(
        "https://mistral.ai",
        key,
        ["mistral-small-latest", "open-mistral-nemo", "codestral-latest"],
        "mistral",
        prompt
    )

def _roep_zhipu(prompt: str) -> tuple[str, str]:
    key = os.environ.get("ZHIPU_API_KEY", "").strip()
    return _roep_openai_compatibel(
        "https://bigmodel.cn",
        key,
        ["glm-4-flash"],
        "zhipu",
        prompt
    )

def _roep_cerebras(prompt: str) -> tuple[str, str]:
    key = os.environ.get("CEREBRAS_API_KEY", "").strip()
    return _roep_openai_compatibel(
        "https://cerebras.ai",
        key,
        ["llama-3.3-70b", "qwen-3-32b"],
        "cerebras",
        prompt
    )

def _roep_siliconflow(prompt: str) -> tuple[str, str]:
    key = os.environ.get("SILICONFLOW_API_KEY", "").strip()
    return _roep_openai_compatibel(
        "https://siliconflow.cn",
        key,
        ["Qwen/Qwen2.5-7B-Instruct", "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B"],
        "siliconflow",
        prompt
    )
def _roep_groq(prompt: str) -> tuple[str, str]:
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key:
        raise RuntimeError("401 Geen GROQ_API_KEY")
    client = Groq(api_key=key)
    modellen = [
        m.id for m in client.models.list().data
        if "whisper" not in m.id and "guard" not in m.id and "tts" not in m.id and "vision" not in m.id
    ]
    kandidaten = [m for m in modellen if "llama-3.3" in m or "llama-3.1" in m] or modellen
    random.shuffle(kandidaten)
    laatste_err = ""
    for gekozen in kandidaten[:2]:
        try:
            resp = client.chat.completions.create(
                model=gekozen,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            return resp.choices[0].message.content, f"groq/{gekozen}"
        except Exception as e:
            laatste_err = str(e)
            continue
    raise RuntimeError(laatste_err)

def _roep_github_models(prompt: str) -> tuple[str, str]:
    token = (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or "").strip()
    return _roep_openai_compatibel(
        "https://github.ai",
        token,
        ["openai/gpt-4o-mini", "meta/Llama-3.3-70B-Instruct", "mistral-ai/Mistral-Small"],
        "github",
        prompt
    )

def _roep_huggingface(prompt: str) -> tuple[str, str]:
    token = os.environ.get("HF_TOKEN", "").strip()
    return _roep_openai_compatibel(
        "https://huggingface.co",
        token,
        ["Qwen/Qwen2.5-Coder-32B-Instruct", "meta-llama/Llama-3.3-70B-Instruct"],
        "huggingface",
        prompt
    )

def _roep_openrouter(prompt: str) -> tuple[str, str]:
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise RuntimeError("401 Geen OPENROUTER_API_KEY")
    with OpenRouter(api_key=key) as client:
        resp = client.chat.send(
            model="openrouter/free",
            messages=[{"role": "user", "content": prompt}]
        )
        gebruikt = getattr(resp, "model", "openrouter/free")
        return resp.choices[0].message.content, f"openrouter/{gebruikt}"

def _roep_gemini(prompt: str) -> tuple[str, str]:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("401 Geen GEMINI_API_KEY")
    client = genai.Client(api_key=key)
    laatste = ""
    for model in ("gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-2.0-flash"):
        try:
            resp = client.models.generate_content(model=model, contents=prompt)
            return resp.text, f"google/{model}"
        except Exception as e:
            laatste = str(e)
            continue
    raise RuntimeError(laatste)

def _roep_claude(prompt: str) -> tuple[str, str]:
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise RuntimeError("401 Geen ANTHROPIC_API_KEY")
    client = anthropic.Anthropic(api_key=key)
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    )
    return resp.content[0].text, "anthropic/claude-sonnet-4-6"

def vraag_ai_met_failover(
    prompt: str,
    voorkeur_shufflen: bool = True,
    exclude_providers: set[str] | None = None,
) -> tuple[str, str]:
    aanbieders = [
        ("mistral", _roep_mistral),
        ("zhipu", _roep_zhipu),
        ("cerebras", _roep_cerebras),
        ("siliconflow", _roep_siliconflow),
        ("groq", _roep_groq),
        ("github", _roep_github_models),
        ("huggingface", _roep_huggingface),
        ("openrouter", _roep_openrouter),
        ("gemini", _roep_gemini),
        ("claude", _roep_claude),
        ("pollinations", _roep_pollinations),
    ]

    exclude = exclude_providers or set()
    actieve = [
        (naam, fn) for naam, fn in aanbieders
        if naam not in UITGESCHAKELDE_AANBIEDERS and naam not in exclude
    ]
    if not actieve:
        UITGESCHAKELDE_AANBIEDERS.clear()
        actieve = [(naam, fn) for naam, fn in aanbieders if naam not in exclude]
    if not actieve:
        raise RuntimeError(
            f'Alle aanbieders zijn uitgesloten via exclude_providers={exclude}'
        )

    if voorkeur_shufflen:
        random.shuffle(actieve)

    laatste_fout = ""
    for naam, fn in actieve:
        try:
            tekst, model_id = fn(prompt)
            if tekst and tekst.strip():
                return tekst.strip(), model_id
        except Exception as e:
            fout_str = str(e)
            laatste_fout = fout_str
            if is_definitieve_krediet_fout(fout_str):
                print(f"[Circuit Breaker] Aanbieder '{naam}' definitief uitgeschakeld: {fout_str[:120]}")
                UITGESCHAKELDE_AANBIEDERS.add(naam)
            else:
                print(f"[Failover] Aanbieder '{naam}' tijdelijk overgeslagen: {fout_str[:120]}")
            time.sleep(random.uniform(0.5, 2.0))

    raise RuntimeError(f"Alle geconfigureerde AI-aanbieders zijn uitgeput of onbereikbaar. Laatste fout: {laatste_fout}")
