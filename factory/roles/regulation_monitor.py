"""
Regulation Monitor — Fase 2B rol.

Monitort AI Act, GDPR en NIS2 op wijzigingen. Maakt voorstellen als GitHub-issues,
voert nooit directe wijzigingen door. Respecteert Quota Governor en
AUTONOMY_BOUNDARIES.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests


# ---------------------------------------------------------------------------
# Configuratie
# ---------------------------------------------------------------------------

SOURCES = {
    "ai_act": {
        "url": "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689",
        "label": "EU AI Act",
        "category": "regulation",
    },
    "gdpr": {
        "url": "https://eur-lex.europa.eu/eli/reg/2016/679/oj",
        "label": "GDPR",
        "category": "regulation",
    },
    "nis2": {
        "url": "https://eur-lex.europa.eu/eli/dir/2022/2555/oj",
        "label": "NIS2",
        "category": "regulation",
    },
}

STATE_FILE = Path("factory/state/regulation_monitor.json")
PROVENANCE_FILE = Path("factory/state/provenance.jsonl")

GITHUB_API = "https://api.github.com"
GITHUB_REPO = os.environ.get("GITHUB_REPOSITORY", "BeniersD/ASC-Core")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

# Quota Governor hook — optioneel, degradeert netjes als die er niet is.
try:
    from factory.infra.quota_governor import QuotaGovernor  # type: ignore
except Exception:  # pragma: no cover
    QuotaGovernor = None  # type: ignore


# ---------------------------------------------------------------------------
# Datatypes
# ---------------------------------------------------------------------------

@dataclass
class SourceSnapshot:
    key: str
    label: str
    url: str
    sha256: str
    fetched_at: str
    size_bytes: int


@dataclass
class ChangeEvent:
    key: str
    label: str
    old_sha256: Optional[str]
    new_sha256: str
    detected_at: str
    issue_number: Optional[int] = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_state() -> dict:
    if not STATE_FILE.exists():
        return {"sources": {}, "last_run": None}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"sources": {}, "last_run": None}


def _save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, sort_keys=True), encoding="utf-8")


def _log_provenance(entry: dict) -> None:
    PROVENANCE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with PROVENANCE_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")


def _quota_check(service: str, cost: int = 1) -> bool:
    """Vraagt de Quota Governor om toestemming. Zonder governor: sta toe."""
    if QuotaGovernor is None:
        return True
    try:
        gov = QuotaGovernor()
        return bool(gov.allow(service=service, cost=cost))
    except Exception:
        # Bij twijfel: liever doorgaan dan stilvallen — maar log het.
        _log_provenance({
            "event": "quota_governor_error",
            "service": service,
            "ts": _now(),
        })
        return True


def _fetch(url: str, timeout: int = 30) -> Optional[bytes]:
    if not _quota_check("regulation_monitor.fetch"):
        return None
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": "ASC-Core/1.0"})
        resp.raise_for_status()
        _log_provenance({
            "event": "fetch",
            "url": url,
            "status": resp.status_code,
            "bytes": len(resp.content),
            "ts": _now(),
        })
        return resp.content
    except requests.RequestException as exc:
        _log_provenance({
            "event": "fetch_error",
            "url": url,
            "error": str(exc),
            "ts": _now(),
        })
        return None


def _create_issue(title: str, body: str, labels: list[str]) -> Optional[int]:
    if not GITHUB_TOKEN:
        _log_provenance({
            "event": "issue_skipped",
            "reason": "no GITHUB_TOKEN",
            "title": title,
            "ts": _now(),
        })
        return None
    if not _quota_check("regulation_monitor.issue"):
        return None
    try:
        resp = requests.post(
            f"{GITHUB_API}/repos/{GITHUB_REPO}/issues",
            headers={
                "Authorization": f"Bearer {GITHUB_TOKEN}",
                "Accept": "application/vnd.github+json",
            },
            json={"title": title, "body": body, "labels": labels},
            timeout=30,
        )
        if resp.status_code in (200, 201):
            data = resp.json()
            _log_provenance({
                "event": "issue_created",
                "number": data.get("number"),
                "title": title,
                "ts": _now(),
            })
            return data.get("number")
        _log_provenance({
            "event": "issue_error",
            "status": resp.status_code,
            "body": resp.text[:500],
            "ts": _now(),
        })
        return None
    except requests.RequestException as exc:
        _log_provenance({
            "event": "issue_error",
            "error": str(exc),
            "ts": _now(),
        })
        return None


# ---------------------------------------------------------------------------
# Hoofdlogica
# ---------------------------------------------------------------------------

def _snapshot_source(key: str, cfg: dict) -> Optional[SourceSnapshot]:
    data = _fetch(cfg["url"])
    if data is None:
        return None
    return SourceSnapshot(
        key=key,
        label=cfg["label"],
        url=cfg["url"],
        sha256=_sha256(data),
        fetched_at=_now(),
        size_bytes=len(data),
    )


def _detect_changes(state: dict) -> list[ChangeEvent]:
    changes: list[ChangeEvent] = []
    known = state.get("sources", {})

    for key, cfg in SOURCES.items():
        snap = _snapshot_source(key, cfg)
        if snap is None:
            continue

        old_sha = known.get(key, {}).get("sha256")
        if old_sha and old_sha != snap.sha256:
            changes.append(ChangeEvent(
                key=key,
                label=cfg["label"],
                old_sha256=old_sha,
                new_sha256=snap.sha256,
                detected_at=snap.fetched_at,
            ))
        known[key] = asdict(snap)

    state["sources"] = known
    state["last_run"] = _now()
    return changes


def _issue_body(ev: ChangeEvent) -> str:
    return f"""## Regulation Monitor — wijziging gedetecteerd

**Bron:** {ev.label}  
**URL:** {SOURCES[ev.key]['url']}  
**Oud hash:** `{ev.old_sha256}`  
**Nieuw hash:** `{ev.new_sha256}`  
**Gedetecteerd:** {ev.detected_at}

### Wat dit betekent

De inhoud van de bron is gewijzigd. Dit is een **voorstel** — geen wijziging.
De organisatie voert niets zelfstandig door.

### Verzoek aan de Owner / Chief Compliance Officer

1. Beoordeel of de wijziging relevant is voor ASC-Core.
2. Bepaal of een aanpassing van rollen, gates of documentatie nodig is.
3. Ratificeer of wijs af via `owner-ratification`-label.

### Grenzen

- Geen directe wijziging van code of grondwet.
- Geen automatische actie buiten de sandbox.
- Respecteert `AUTONOMY_BOUNDARIES.md` en `FREE_TIER_POLICY.md`.
"""


def run() -> int:
    """Voert één monitor-cyclus uit. Retourneert aantal nieuwe events."""
    state = _load_state()
    changes = _detect_changes(state)

    for ev in changes:
        issue_number = _create_issue(
            title=f"[compliance] {ev.label} gewijzigd ({ev.new_sha256[:12]})",
            body=_issue_body(ev),
            labels=["compliance", "owner-ratification", "regulation-monitor"],
        )
        ev.issue_number = issue_number
        _log_provenance({
            "event": "change_detected",
            "key": ev.key,
            "old_sha256": ev.old_sha256,
            "new_sha256": ev.new_sha256,
            "issue_number": issue_number,
            "ts": ev.detected_at,
        })

    _save_state(state)
    return len(changes)


if __name__ == "__main__":
    n = run()
    print(f"regulation_monitor: {n} wijziging(en) gedetecteerd")
    # Exit 0 ook bij 0 wijzigingen — de workflow moet niet falen op stilte.
    raise SystemExit(0)
