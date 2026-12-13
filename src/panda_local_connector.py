#!/usr/bin/env python3
"""Rabat ADB local : lecture et préparation seulement, AUCUN exécuteur de device.

Décisions du propriétaire appliquées ici :
  * aucun lanceur graphique propriétaire n'est utilisé ni référencé ;
  * aucun APK, root, SMS, appel ou écriture sur un téléphone ;
  * actions refusées une fois pour toutes jamais réhabilitées ;
  * ``approved_once`` explicite et daté, un seul enregistrement à la fois ;
  * SIM ``READY`` prouvée par une lecture ADB fraîche (<= 7 jours) ;
  * ``live_verified`` interdit ici : rien n'est exécuté dans ce module.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import gsm_actions
import gsm_bridge

SRC = Path(__file__).resolve().parent
STATE_DIR = SRC.parent / "state"
STATUS_PATH = STATE_DIR / "panda_local_connector.json"
REQUESTS_PATH = STATE_DIR / "action_requests.json"
TTL_DAYS = 7
ALLOWED_STATUSES = frozenset({
    "live_verified", "implemented_unverified", "not_available", "needs_user_data",
})
# Refus explicite du propriétaire : ces identifiants ne peuvent jamais passer.
DENIED_IDS = frozenset({"act-d41a4ce941", "act-462def74e6"})


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _stamp(moment: datetime) -> str:
    return moment.isoformat(timespec="seconds").replace("+00:00", "Z")


def _read_json(path: Path) -> Optional[dict[str, Any]]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def _parse_stamp(value: Any) -> Optional[datetime]:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _fresh(report: Optional[dict[str, Any]], now: datetime) -> bool:
    if not report:
        return False
    checked = _parse_stamp(report.get("checkedAt"))
    if not checked or checked > now + timedelta(minutes=5):
        return False
    if now - checked > timedelta(days=TTL_DAYS):
        return False
    expires = _parse_stamp(report.get("expiresAt"))
    return not expires or expires >= now


def local_endpoint() -> dict[str, Any]:
    """Décrit le point d'accès ADB déjà présent, sans rien lancer."""
    adb = gsm_bridge.adb_path()
    return {
        "transport": "local_adb_loopback",
        "adb": str(adb) if adb else None,
        "adbPort": gsm_bridge.adb_port(),
        "readOnly": True,
        "cloudContacted": False,
        "proprietaryLauncherUsed": False,
        "deviceActionExecuted": False,
    }


def fleet_snapshot(state_dir: Path = STATE_DIR, now: Optional[datetime] = None) -> dict[str, Any]:
    """Lit la preuve ADB locale ; aucun chiffre n'est inventé."""
    moment = now or _now()
    directory = Path(state_dir)
    gsm = _read_json(directory / "gsm_status.json")
    fresh = _fresh(gsm, moment)
    devices = gsm.get("devices") if gsm else []
    devices = [row for row in devices if isinstance(row, dict)] if isinstance(devices, list) else []
    ready = [
        str(row.get("serial") or "") for row in devices
        if fresh and str(row.get("sim_state") or "").upper() == "READY"
    ]
    return {
        "evidenceFresh": fresh,
        "checkedAt": gsm.get("checkedAt") if fresh else None,
        "adbOnline": int(gsm.get("online") or 0) if fresh and str(gsm.get("online") or "").isdigit() else 0,
        "simReady": len(ready),
        "readySerials": ready,
        "source": "state/gsm_status.json",
    }


def _blocked(reason: str, action: Any = None) -> dict[str, Any]:
    return {
        "status": "blocked",
        "reason": reason,
        "ready": False,
        "sent": False,
        "executed": False,
        "action": action if isinstance(action, str) else None,
        "next": "Aucune commande envoyée ; corriger la porte bloquante.",
    }


def _load_requests(state_dir: Path) -> list[dict[str, Any]]:
    raw = _read_json(Path(state_dir) / REQUESTS_PATH.name)
    if not raw:
        return []
    rows = raw.get("requests") if isinstance(raw.get("requests"), list) else raw.get("actions")
    if not isinstance(rows, list):
        # Le magasin historique est une liste JSON brute.
        try:
            value = json.loads((Path(state_dir) / REQUESTS_PATH.name).read_text(encoding="utf-8"))
            rows = value if isinstance(value, list) else []
        except (OSError, ValueError):
            rows = []
    return [row for row in rows if isinstance(row, dict)]


def _resolve_approval(approval_id: str, state_dir: Path) -> dict[str, Any]:
    """Sans identifiant explicite, accepte au plus UNE demande en attente.

    Une demande déjà ``approved_once`` n'est jamais réutilisée automatiquement :
    chaque envoi exige une décision explicite nouvelle.
    """
    rows = _load_requests(state_dir)
    if approval_id:
        match = next((row for row in rows if str(row.get("id")) == approval_id), None)
        return dict(match) if match else {"status": "not_found", "id": approval_id}
    pending = [row for row in rows if str(row.get("status")) == "proposed"]
    if len(pending) == 1:
        return dict(pending[0])
    return {
        "status": "ambiguous" if pending else "approval_missing",
        "pendingCount": len(pending),
    }


def prepare(
    request: dict[str, Any],
    gsm_status: Optional[dict[str, Any]] = None,
    approval: Optional[dict[str, Any]] = None,
    state_dir: Path = STATE_DIR,
) -> dict[str, Any]:
    """Valide sans exécuter. Ne retourne ni argv, ni commande, ni réceptif réel."""
    payload = dict(request) if isinstance(request, dict) else {}
    action = payload.get("action")
    approval_id = str(payload.get("approvalId") or "").strip()
    if approval_id in DENIED_IDS:
        return _blocked("owner_denied_action", action)

    granted = dict(approval) if isinstance(approval, dict) and approval else _resolve_approval(
        approval_id, Path(state_dir))
    if str(granted.get("id") or "") in DENIED_IDS:
        return _blocked("owner_denied_action", action)
    if granted.get("status") in ("ambiguous", "approval_missing", "not_found"):
        return _blocked(str(granted["status"]), action)

    expected = granted.get("action")
    if expected and expected != action:
        return _blocked("approval_action_mismatch", action)

    clean = {key: value for key, value in payload.items() if key != "approvalId"}
    gsm = gsm_status if isinstance(gsm_status, dict) else (
        _read_json(Path(state_dir) / "gsm_status.json") or {})
    result = dict(gsm_actions.prepare_action(clean, gsm, granted))
    if result.get("status") != "ready":
        result["executed"] = False
        return result

    result.update({
        "status": "implemented_unverified",
        "executed": False,
        "sent": False,
        "approvalId": str(granted.get("id") or ""),
        "endpoint": local_endpoint(),
        "next": (
            "Toutes les portes sont ouvertes, mais aucun exécuteur local approuvé n'est branché. "
            "Aucun SMS, appel, APK ou root n'a été effectué."
        ),
    })
    return result


def report(state_dir: Path = STATE_DIR, now: Optional[datetime] = None) -> dict[str, Any]:
    """État public du rabat : jamais ``live_verified`` sans exécution réelle."""
    moment = now or _now()
    directory = Path(state_dir)
    endpoint = local_endpoint()
    fleet = fleet_snapshot(directory, moment)
    if endpoint["adb"] is None:
        status, reason = "not_available", "adb local introuvable"
    elif not fleet["evidenceFresh"]:
        status, reason = "needs_user_data", "preuve ADB absente ou trop ancienne"
    elif fleet["simReady"] == 0:
        status, reason = "needs_user_data", "aucune SIM READY prouvée localement"
    else:
        status = "implemented_unverified"
        reason = "lecture et préparation prêtes ; aucun exécuteur de device branché"
    payload = {
        "status": status,
        "ok": False,
        "executed": False,
        "checkedAt": _stamp(moment),
        "reason": reason,
        "endpoint": endpoint,
        "fleet": fleet,
        "allowedStatuses": sorted(ALLOWED_STATUSES),
        "deniedActionsNeverRetried": sorted(DENIED_IDS),
        "note": (
            "Rabat local en lecture seule. Aucun lanceur propriétaire, aucun cloud, "
            "aucun APK/root/SMS/appel, aucune réutilisation d'approbation."
        ),
    }
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / STATUS_PATH.name
    fd, tmp_name = tempfile.mkstemp(prefix="panda_connector.", suffix=".tmp", dir=str(directory))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(tmp_name, target)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
    return payload


def main() -> None:
    import sys

    print(json.dumps(report(), ensure_ascii=False, indent=2))
    if "--write" in sys.argv[1:]:
        print(f"written {STATUS_PATH}")


if __name__ == "__main__":
    main()
