#!/usr/bin/env python3
"""S2 : enveloppe locale en lecture seule autour du rapport Panda.

Aucune action sur un téléphone, aucun lanceur propriétaire, aucun cloud.
Le HUD utilise ``view()`` : une lecture locale sans recalcul ni écriture du
rapport. Seul le CLI explicite ``--refresh`` peut mettre à jour le rapport
local via ``panda_local_connector.report()``.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import panda_local_connector as connector

SRC = Path(__file__).resolve().parent
STATE_DIR = SRC.parent / "state"
STATUS_PATH = STATE_DIR / "panda_local_connector.json"
AUDIT_PATH = STATE_DIR / "action_audit.jsonl"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _stamp(moment: Optional[datetime] = None) -> str:
    return (moment or _now()).isoformat(timespec="seconds").replace("+00:00", "Z")


def _read_json(path: Path) -> Optional[dict[str, Any]]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def view(state_dir: Path = STATE_DIR, *, audit: bool = True) -> dict[str, Any]:
    """Lit le rapport local existant. Ne calcule rien, ne lance rien."""
    directory = Path(state_dir)
    source = _read_json(directory / STATUS_PATH.name)
    status = source.get("status") if source else None
    if status not in connector.ALLOWED_STATUSES or status == "live_verified":
        reason = ("live_verified interdit pour cette lecture locale"
                  if status == "live_verified" else
                  "rapport Panda local absent ou invalide")
        payload = {
            "status": "needs_user_data",
            "ok": False,
            "executed": False,
            "checkedAt": None,
            "viewedAt": _stamp(),
            "reason": reason,
            "endpoint": connector.local_endpoint(),
            "fleet": {"evidenceFresh": False, "adbOnline": 0, "simReady": 0,
                      "readySerials": [], "source": STATUS_PATH.name},
        }
    else:
        fleet = source.get("fleet") if isinstance(source.get("fleet"), dict) else {}
        payload = {
            "status": status,
            "ok": False,
            "executed": False,
            "checkedAt": source.get("checkedAt"),
            "viewedAt": _stamp(),
            "reason": source.get("reason") or "rapport local lu sans recalcul",
            "endpoint": source.get("endpoint") if isinstance(source.get("endpoint"), dict) else {},
            "fleet": {
                "evidenceFresh": bool(fleet.get("evidenceFresh")),
                "checkedAt": fleet.get("checkedAt"),
                "adbOnline": fleet.get("adbOnline") if isinstance(fleet.get("adbOnline"), int) else 0,
                "simReady": fleet.get("simReady") if isinstance(fleet.get("simReady"), int) else 0,
                "readySerials": fleet.get("readySerials") if isinstance(fleet.get("readySerials"), list) else [],
                "source": fleet.get("source") or STATUS_PATH.name,
            },
        }
    if audit:
        _audit(directory, "panda_readonly_view", payload)
    return payload


def hud_text(payload: dict[str, Any]) -> str:
    """Phrase courte pour l'affichage / la lecture vocale locale."""
    fleet = payload.get("fleet") if isinstance(payload.get("fleet"), dict) else {}
    return (f"Panda: {payload.get('status')} — "
            f"ADB {fleet.get('adbOnline', 0)}, SIM READY {fleet.get('simReady', 0)}, "
            "aucune action exécutée.")


def refresh(state_dir: Path = STATE_DIR) -> dict[str, Any]:
    """Recalcule UNIQUEMENT le rapport local ; jamais d'action sur device."""
    directory = Path(state_dir)
    payload = connector.report(directory)
    _audit(directory, "panda_readonly_refresh", payload)
    return payload


def _audit(directory: Path, kind: str, payload: dict[str, Any]) -> None:
    """Trace minimale : aucun secret, aucun destinataire, aucun contenu."""
    directory.mkdir(parents=True, exist_ok=True)
    row = {
        "at": _stamp(),
        "actor": "local-readonly",
        "kind": kind,
        "status": payload.get("status"),
        "checkedAt": payload.get("checkedAt"),
        "result": "read_only_no_device_action",
    }
    with (directory / AUDIT_PATH.name).open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def main(argv: Optional[list[str]] = None) -> None:
    args = list(argv if argv is not None else _argv())
    payload = refresh() if "--refresh" in args else view()
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _argv() -> list[str]:
    import sys
    return sys.argv[1:]


if __name__ == "__main__":
    main()
