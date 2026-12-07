"""
ASC-Core — AI-provider configuratie

Bevat:
- TaskType: het type vraag (code, review, spec-parsing, math, ...)
- ProviderSpec: per provider de modellen per taak, rate-limits, GDPR-status
- PROVIDERS: alle providers behalve Pollinations (GDPR)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class TaskType(str, Enum):
    GENERAL = "general"
    CODE_GENERATION = "code_generation"
    CODE_REVIEW = "code_review"
    SPEC_PARSING = "spec_parsing"
    MATH_REASONING = "math_reasoning"
    CLASSIFICATION = "classification"
    LONG_CONTEXT = "long_context"
    LATEX_FIX = "latex_fix"


@dataclass(frozen=True)
class ProviderSpec:
    name: str
    env_key: str
    tier: str                       # "free" | "free_tier" | "paid"
    supports_json_mode: bool
    latency_class: str              # "fast" | "medium" | "slow"
    gdpr_safe: bool                 # EU of expliciete DPA
    default_rpm: int
    default_tpm: int
    available_models: tuple[str, ...]
    task_models: dict[TaskType, tuple[str, ...]] = field(default_factory=dict)

    def models_for(self, task: TaskType) -> tuple[str, ...]:
        if task in self.task_models:
            return self.task_models[task]
        return self.task_models.get(TaskType.GENERAL, self.available_models[:1])


_LATENCY_RANK = {"fast": 1.0, "medium": 0.6, "slow": 0.3}


def latency_score(provider: ProviderSpec) -> float:
    return _LATENCY_RANK.get(provider.latency_class, 0.5)


PROVIDERS: dict[str, ProviderSpec] = {
    "groq": ProviderSpec(
        name="groq", env_key="GROQ_API_KEY",
        tier="free_tier", supports_json_mode=True,
        latency_class="fast", gdpr_safe=False,
        default_rpm=30, default_tpm=6000,
        available_models=("llama-3.3-70b-versatile", "llama-3.1-8b-instant",
                          "qwen-2.5-coder-32b", "deepseek-r1-distill-llama-70b"),
        task_models={
            TaskType.GENERAL: ("llama-3.3-70b-versatile", "llama-3.1-8b-instant"),
            TaskType.CODE_GENERATION: ("qwen-2.5-coder-32b", "llama-3.3-70b-versatile"),
            TaskType.CODE_REVIEW: ("llama-3.3-70b-versatile", "qwen-2.5-coder-32b"),
            TaskType.SPEC_PARSING: ("llama-3.3-70b-versatile",),
            TaskType.MATH_REASONING: ("deepseek-r1-distill-llama-70b", "llama-3.3-70b-versatile"),
            TaskType.CLASSIFICATION: ("llama-3.1-8b-instant",),
            TaskType.LATEX_FIX: ("llama-3.3-70b-versatile",),
        },
    ),
    "gemini": ProviderSpec(
        name="gemini", env_key="GEMINI_API_KEY",
        tier="free_tier", supports_json_mode=True,
        latency_class="medium", gdpr_safe=True,
        default_rpm=15, default_tpm=1_000_000,
        available_models=("gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-2.0-flash"),
        task_models={
            TaskType.GENERAL: ("gemini-3.5-flash-lite", "gemini-2.5-flash"),
            TaskType.CODE_GENERATION: ("gemini-2.5-flash", "gemini-3.5-flash-lite"),
            TaskType.CODE_REVIEW: ("gemini-2.5-flash", "gemini-3.5-flash-lite"),
            TaskType.SPEC_PARSING: ("gemini-3.5-flash-lite", "gemini-2.5-flash"),
            TaskType.MATH_REASONING: ("gemini-2.5-flash",),
            TaskType.LONG_CONTEXT: ("gemini-2.5-flash",),
            TaskType.LATEX_FIX: ("gemini-2.5-flash", "gemini-3.5-flash-lite"),
        },
    ),
    "claude": ProviderSpec(
        name="claude", env_key="ANTHROPIC_API_KEY",
        tier="paid", supports_json_mode=True,
        latency_class="medium", gdpr_safe=True,
        default_rpm=50, default_tpm=400_000,
        available_models=("claude-sonnet-4-6",),
        task_models={
            TaskType.GENERAL: ("claude-sonnet-4-6",),
            TaskType.CODE_GENERATION: ("claude-sonnet-4-6",),
            TaskType.CODE_REVIEW: ("claude-sonnet-4-6",),
            TaskType.MATH_REASONING: ("claude-sonnet-4-6",),
            TaskType.LONG_CONTEXT: ("claude-sonnet-4-6",),
        },
    ),
    "mistral": ProviderSpec(
        name="mistral", env_key="MISTRAL_API_KEY",
        tier="free_tier", supports_json_mode=True,
        latency_class="medium", gdpr_safe=True,
        default_rpm=60, default_tpm=500_000,
        available_models=("mistral-small-latest", "open-mistral-nemo", "codestral-latest"),
        task_models={
            TaskType.GENERAL: ("mistral-small-latest",),
            TaskType.CODE_GENERATION: ("codestral-latest", "mistral-small-latest"),
            TaskType.CODE_REVIEW: ("mistral-small-latest",),
            TaskType.SPEC_PARSING: ("mistral-small-latest",),
            TaskType.CLASSIFICATION: ("open-mistral-nemo",),
        },
    ),
    "cerebras": ProviderSpec(
        name="cerebras", env_key="CEREBRAS_API_KEY",
        tier="free_tier", supports_json_mode=True,
        latency_class="fast", gdpr_safe=False,
        default_rpm=30, default_tpm=60_000,
        available_models=("llama-3.3-70b", "qwen-3-32b"),
        task_models={
            TaskType.GENERAL: ("llama-3.3-70b",),
            TaskType.CODE_GENERATION: ("qwen-3-32b", "llama-3.3-70b"),
            TaskType.CODE_REVIEW: ("llama-3.3-70b",),
        },
    ),
    "openrouter": ProviderSpec(
        name="openrouter", env_key="OPENROUTER_API_KEY",
        tier="free_tier", supports_json_mode=True,
        latency_class="medium", gdpr_safe=False,
        default_rpm=20, default_tpm=200_000,
        available_models=("openrouter/free",),
        task_models={t: ("openrouter/free",) for t in TaskType},
    ),
    "github": ProviderSpec(
        name="github", env_key="GH_TOKEN",
        tier="free_tier", supports_json_mode=True,
        latency_class="medium", gdpr_safe=True,
        default_rpm=15, default_tpm=150_000,
        available_models=("openai/gpt-4o-mini", "meta/Llama-3.3-70B-Instruct",
                          "mistral-ai/Mistral-Small"),
        task_models={
            TaskType.GENERAL: ("openai/gpt-4o-mini",),
            TaskType.CODE_GENERATION: ("openai/gpt-4o-mini", "meta/Llama-3.3-70B-Instruct"),
            TaskType.CODE_REVIEW: ("openai/gpt-4o-mini",),
            TaskType.SPEC_PARSING: ("openai/gpt-4o-mini",),
        },
    ),
    "huggingface": ProviderSpec(
        name="huggingface", env_key="HF_TOKEN",
        tier="free_tier", supports_json_mode=False,
        latency_class="slow", gdpr_safe=True,
        default_rpm=10, default_tpm=50_000,
        available_models=("Qwen/Qwen2.5-Coder-32B-Instruct", "meta-llama/Llama-3.3-70B-Instruct"),
        task_models={
            TaskType.GENERAL: ("meta-llama/Llama-3.3-70B-Instruct",),
            TaskType.CODE_GENERATION: ("Qwen/Qwen2.5-Coder-32B-Instruct",),
        },
    ),
    "zhipu": ProviderSpec(
        name="zhipu", env_key="ZHIPU_API_KEY",
        tier="free_tier", supports_json_mode=True,
        latency_class="medium", gdpr_safe=False,
        default_rpm=30, default_tpm=100_000,
        available_models=("glm-4-flash",),
        task_models={t: ("glm-4-flash",) for t in TaskType},
    ),
    "siliconflow": ProviderSpec(
        name="siliconflow", env_key="SILICONFLOW_API_KEY",
        tier="free_tier", supports_json_mode=False,
        latency_class="medium", gdpr_safe=False,
        default_rpm=30, default_tpm=100_000,
        available_models=("Qwen/Qwen2.5-7B-Instruct",
                          "deepseek-ai/DeepSeek-R1-Distill-Qwen-7B"),
        task_models={
            TaskType.GENERAL: ("Qwen/Qwen2.5-7B-Instruct",),
            TaskType.CODE_GENERATION: ("Qwen/Qwen2.5-7B-Instruct",),
            TaskType.MATH_REASONING: ("deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",),
        },
    ),
}
