#!/usr/bin/env python3
"""
Quota Governor — free-tier afdwinging.

Beheert quota per gratis dienst. Weigert calls bij uitputting en blokkeert
betaalde providers als ASC_FREE_TIER_ONLY=1.

Wordt aangeroepen door:
- ai_router (elke LLM call via allow/consume)
- regulation_monitor (elke HTTP call)
- workflow preflight (per job)

Gebruik:
    python -m factory.infra.quota_governor status
    python -m factory.infra.quota_governor use --service groq --cost 1
    python -m factory.infra.quota_governor preflight --job parallel-developers
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
STATE_DIR = REPO_ROOT / "factory" / "state"
QUOTA_FILE = STATE_DIR / "quota.json"
QUOTA_EVENTS = STATE_DIR / "quota_events.jsonl"

# Standaardprofielen. Pas aan op je werkelijke gratis limieten.
# "window_s" is het resetvenster. "on_exhausted" bepaalt het gedrag.
DEFAULT_PROFILES = {
    "groq":            {"free_quota": 14400, "window_s": 86400,   "on_exhausted": "queue"},
    "openrouter":      {"free_quota": 200,   "window_s": 86400,   "on_exhausted": "queue"},
    "gemini":          {"free_quota": 1500,  "window_s": 86400,   "on_exhausted": "queue"},
    "hf":              {"free_quota": 300,   "window_s": 86400,   "on_exhausted": "queue"},
    "github_api":      {"free_quota": 5000,  "window_s": 3600,    "on_exhausted": "degrade"},
    "github_actions":  {"free_quota": 2000,  "window_s": 2592000, "on_exhausted": "degrade"},
    "regulation_monitor.fetch": {"free_quota": 500, "window_s": 86400, "on_exhausted": "degrade"},
    "regulation_monitor.issue": {"free_quota": 100, "window_s": 86400, "on_exhausted": "degrade"},
}

# Betaalde providers — geweigerd als ASC_FREE_TIER_ONLY=1.
PAID_PROVIDERS = {"anthropic", "openai", "mistral", "cohere", "azure-openai", "azure"}


@dataclass
class QuotaEntry:
    service: str
    used: int
    limit: int
    window_s: int
    window_start: float
    on_exhausted: str


def _now_ts() -> float:
    return time.time()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_state() -> dict:
    if not QUOTA_FILE.exists():
        return {"services": {}, "last_reset": None}
    try:
        return json.loads(QUOTA_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"services": {}, "last_reset": None}


def _save_state(state: dict) -> None:
    QUOTA_FILE.parent.mkdir(parents=True, exist_ok=True)
    QUOTA_FILE.write_text(json.dumps(state, indent=2, sort_keys=True), encoding="utf-8")


def _free_only() -> bool:
    return os.environ.get("ASC_FREE_TIER_ONLY", "0") == "1"


def _log_event(event: dict) -> None:
    QUOTA_EVENTS.parent.mkdir(parents=True, exist_ok=True)
    with QUOTA_EVENTS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, sort_keys=True) + "\n")


class QuotaGovernor:
    """Beheert quota voor gratis diensten."""

    def __init__(self, profiles: Optional[dict] = None, state_file: Optional[Path] = None):
        self.profiles = profiles or DEFAULT_PROFILES
        self.state_file = state_file or QUOTA_FILE
        self.state = _load_state() if state_file is None else (
            json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {"services": {}}
        )

    def _entry(self, service: str) -> QuotaEntry:
        now = _now_ts()
        prof = self.profiles.get(
            service,
            {"free_quota": 1000, "window_s": 86400, "on_exhausted": "degrade"},
        )
        raw = self.state.get("services", {}).get(service, {})
        window_start = float(raw.get("window_start", 0))
        used = int(raw.get("used", 0))
        if now - window_start >= prof["window_s"]:
            used = 0
            window_start = now
        return QuotaEntry(
            service=service,
            used=used,
            limit=int(prof["free_quota"]),
            window_s=int(prof["window_s"]),
            window_start=window_start,
            on_exhausted=prof["on_exhausted"],
        )

    def _write(self, entry: QuotaEntry) -> None:
        self.state.setdefault("services", {})[entry.service] = {
            "used": entry.used,
            "limit": entry.limit,
            "window_s": entry.window_s,
            "window_start": entry.window_start,
            "on_exhausted": entry.on_exhausted,
            "updated_at": _now_iso(),
        }
        self.state["last_reset"] = _now_iso()
        _save_state(self.state)

    def allow(self, service: str, cost: int = 1) -> bool:
        """Retourneert True als de call mag doorgaan."""
        if _free_only() and service.split(".")[0].lower() in PAID_PROVIDERS:
            _log_event({"event": "blocked_paid", "service": service, "ts": _now_iso()})
            return False
        entry = self._entry(service)
        remaining = entry.limit - entry.used
        if remaining >= cost:
            return True
        _log_event({
            "event": "quota_exhausted",
            "service": service,
            "used": entry.used,
            "limit": entry.limit,
            "on_exhausted": entry.on_exhausted,
            "ts": _now_iso(),
        })
        return False

    def consume(self, service: str, cost: int = 1) -> bool:
        if not self.allow(service, cost):
            return False
        entry = self._entry(service)
        entry.used += cost
        self._write(entry)
        return True

    def status(self) -> dict:
        out = {}
        for service in self.profiles:
            entry = self._entry(service)
            remaining = entry.limit - entry.used
            out[service] = {
                "used": entry.used,
                "limit": entry.limit,
                "remaining": remaining,
                "pct_used": round(100 * entry.used / entry.limit, 1) if entry.limit else 0,
                "on_exhausted": entry.on_exhausted,
                "window_s": entry.window_s,
            }
        return out

    def preflight(self, job: str) -> tuple[bool, dict]:
        """Controleert of een job genoeg quota heeft om te starten."""
        critical = ["github_actions", "groq", "openrouter", "gemini"]
        report = {}
        ok = True
        for service in critical:
            if service not in self.profiles:
                continue
            entry = self._entry(service)
            remaining = entry.limit - entry.used
            pct_used = round(100 * entry.used / entry.limit, 1) if entry.limit else 0
            report[service] = {
                "remaining": remaining,
                "limit": entry.limit,
                "pct_used": pct_used,
            }
            # Job start niet als een kritieke bron < 10% over heeft.
            if remaining < max(1, int(entry.limit * 0.10)):
                ok = False
        return ok, report


def _cmd_status() -> int:
    g = QuotaGovernor()
    print(json.dumps(g.status(), indent=2, sort_keys=True))
    return 0


def _cmd_use(service: str, cost: int) -> int:
    g = QuotaGovernor()
    if g.consume(service, cost):
        print(f"ok: {service} +{cost}")
        return 0
    print(f"denied: {service} (quota exhausted of betaald)", file=sys.stderr)
    return 1


def _cmd_preflight(job: str) -> int:
    g = QuotaGovernor()
    ok, report = g.preflight(job)
    print(json.dumps({"job": job, "ok": ok, "report": report}, indent=2, sort_keys=True))
    if not ok:
        print(
            f"[quota_governor] ✗ onvoldoende quota voor job '{job}'. "
            f"Zie CAPACITY_MODEL.md §5/§8.",
            file=sys.stderr,
        )
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Quota Governor")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Toon quota-status")

    p_use = sub.add_parser("use", help="Verbruik quota")
    p_use.add_argument("--service", required=True)
    p_use.add_argument("--cost", type=int, default=1)

    p_pre = sub.add_parser("preflight", help="Controleer of een job mag starten")
    p_pre.add_argument("--job", required=True)

    args = parser.parse_args()

    if args.cmd == "status":
        return _cmd_status()
    if args.cmd == "use":
        return _cmd_use(args.service, args.cost)
    if args.cmd == "preflight":
        return _cmd_preflight(args.job)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
