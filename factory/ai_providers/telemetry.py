"""
ASC-Core — AI-telemetrie: reputatie, rate-limiting, metrics.

- Reputatie: per (provider, task_type) succes-rate, persistent in metrics/reputation.json
- Rate-limits: in-memory sliding window per provider (reset per proces)
- Metrics: append-only JSONL in metrics/ai_calls.jsonl
"""
from __future__ import annotations

import json
import os
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from factory.ai_providers.config import PROVIDERS, ProviderSpec, TaskType


_METRICS_DIR = Path("metrics")
_METRICS_DIR.mkdir(exist_ok=True)
_REPUTATION_PATH = _METRICS_DIR / "reputation.json"
_CALLS_LOG = _METRICS_DIR / "ai_calls.jsonl"


@dataclass
class _RateWindow:
    requests: deque = field(default_factory=lambda: deque())
    tokens: deque = field(default_factory=lambda: deque())


class Telemetry:
    """Singleton-achtige state-holder; gebruik via `telemetry` hieronder."""

    def __init__(self) -> None:
        self._reputation: dict[tuple[str, str], dict[str, int]] = {}
        self._windows: dict[str, _RateWindow] = {}
        self._cooldown_until: dict[str, float] = {}
        self._load_reputation()

    # ---------- Reputatie ----------

    def _load_reputation(self) -> None:
        if not _REPUTATION_PATH.exists():
            return
        try:
            raw = json.loads(_REPUTATION_PATH.read_text())
            for key_str, stats in raw.items():
                provider, task = key_str.split("|", 1)
                self._reputation[(provider, task)] = stats
        except Exception:
            pass

    def _save_reputation(self) -> None:
        payload = {
            f"{p}|{t}": stats for (p, t), stats in self._reputation.items()
        }
        try:
            _REPUTATION_PATH.write_text(json.dumps(payload, indent=2))
        except Exception:
            pass

    def record(self, provider: str, task_type: str, success: bool) -> None:
        key = (provider, task_type)
        stats = self._reputation.setdefault(key, {"ok": 0, "fail": 0})
        if success:
            stats["ok"] += 1
        else:
            stats["fail"] += 1
        self._save_reputation()

    def score(self, provider: str, task_type: str) -> float:
        """0.0 (altijd fout) tot 1.0 (altijd goed). 0.5 = onbekend."""
        stats = self._reputation.get((provider, task_type))
        if not stats:
            return 0.5
        total = stats["ok"] + stats["fail"]
        if total < 3:
            return 0.5  # te weinig data
        return stats["ok"] / total

    # ---------- Rate limit ----------

    def _window(self, provider: str) -> _RateWindow:
        return self._windows.setdefault(provider, _RateWindow())

    def rate_headroom(self, provider: str, spec: ProviderSpec) -> float:
        """0.0 (vol) tot 1.0 (leeg). Gebruikt min(rpm_ratio, tpm_ratio)."""
        now = time.time()
        win = self._window(provider)
        while win.requests and now - win.requests[0] > 60:
            win.requests.popleft()
        while win.tokens and now - win.tokens[0][0] > 60:
            win.tokens.popleft()

        rpm_used = len(win.requests)
        tpm_used = sum(t for _, t in win.tokens)

        rpm_head = max(0.0, 1.0 - rpm_used / max(spec.default_rpm, 1))
        tpm_head = max(0.0, 1.0 - tpm_used / max(spec.default_tpm, 1))
        return min(rpm_head, tpm_head)

    def consume(self, provider: str, estimated_tokens: int) -> None:
        now = time.time()
        win = self._window(provider)
        win.requests.append(now)
        win.tokens.append((now, estimated_tokens))

    # ---------- Cooldown ----------

    def set_cooldown(self, provider: str, seconds: float) -> None:
        self._cooldown_until[provider] = time.time() + seconds

    def in_cooldown(self, provider: str) -> bool:
        return self._cooldown_until.get(provider, 0.0) > time.time()

    # ---------- Metrics ----------

    def log_call(
        self,
        provider: str, model: str, task_type: str,
        latency_ms: float, success: bool,
        estimated_tokens: int = 0, error: str = "",
    ) -> None:
        entry: dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "provider": provider, "model": model, "task": task_type,
            "latency_ms": round(latency_ms, 1),
            "tokens_est": estimated_tokens,
            "ok": success,
        }
        if not success:
            entry["error"] = error[:300]
        try:
            with open(_CALLS_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass


telemetry = Telemetry()
