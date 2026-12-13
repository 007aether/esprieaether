#!/usr/bin/env python3
"""AETHER-GSM — برنامج محلي للقراءة فقط، بدل Panda، بواجهة قريبة منه.

لا منفّذ جهاز، لا APK/root/SMS/call، لا سحابة، لا عضوية.
كل فعل حقيقي كيحتاج serial + مستلم + محتوى + approved_once جديد وSIM READY؛
هاد الوحدة ما كتعطي حتى إمكانية التنفيذ، كتعطي غير حالة صادقة.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

SRC = Path(__file__).resolve().parent
STATE_DIR = SRC.parent / "state"
GSM_PATH = STATE_DIR / "gsm_status.json"
LEGACY_PATH = STATE_DIR / "panda_local_connector.json"
PROGRAM = "AETHER-GSM"
ALLOWED_STATUSES = frozenset({
    "live_verified", "implemented_unverified", "not_available", "needs_user_data",
})
FRESH_DAYS = 7
FUTURE_SKEW = timedelta(minutes=5)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _stamp(moment: Optional[datetime] = None) -> str:
    return (moment or _now()).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse(value: Any) -> Optional[datetime]:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        moment = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def _fresh(row: dict[str, Any]) -> bool:
    moment = _parse(row.get("checkedAt"))
    if moment is None:
        return False
    now = _now()
    return moment <= now + FUTURE_SKEW and now - moment <= timedelta(days=FRESH_DAYS)


def _read_json(path: Path) -> Optional[dict[str, Any]]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def _devices(gsm: dict[str, Any]) -> list[dict[str, Any]]:
    rows = gsm.get("devices")
    if not isinstance(rows, list):
        return []
    result = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        battery = row.get("battery_level")
        result.append({
            "serial": str(row.get("serial") or ""),
            "model": str(row.get("model") or ""),
            "simState": str(row.get("sim_state") or row.get("simState") or ""),
            "batteryLevel": battery if isinstance(battery, int) else None,
            "root": bool(row.get("root")),
            "termux": bool(row.get("termux")),
        })
    return result


def snapshot(state_dir: Path = STATE_DIR) -> dict[str, Any]:
    """قراءة محلية فقط؛ ما كيكتبش، ما كيحسبش على جهاز، ما كيرسلش."""
    directory = Path(state_dir)
    gsm = _read_json(directory / GSM_PATH.name)
    legacy = _read_json(directory / LEGACY_PATH.name)
    fresh = bool(gsm and _fresh(gsm))
    devices = _devices(gsm) if fresh else []
    ready = [row["serial"] for row in devices if row["simState"] == "READY"]
    online = gsm.get("online") if isinstance(gsm, dict) and isinstance(gsm.get("online"), int) else 0
    status = "implemented_unverified" if fresh else "needs_user_data"
    return {
        "program": PROGRAM,
        "status": status,
        "ok": False,
        "executed": False,
        "checkedAt": gsm.get("checkedAt") if fresh else None,
        "viewedAt": _stamp(),
        "reason": ("lecture ADB locale, aucune action" if fresh
                   else "aucune preuve locale fraîche"),
        "fleet": {
            "evidenceFresh": fresh,
            "checkedAt": gsm.get("checkedAt") if fresh else None,
            "total": len(devices),
            "online": online if fresh else 0,
            "simReady": len(ready),
            "readySerials": ready,
            "devices": devices,
            "source": GSM_PATH.name,
        },
        "endpoint": {
            "transport": "local_adb_loopback",
            "adbPort": str(gsm.get("adbPort") or "5038") if gsm else "5038",
            "readOnly": True,
            "cloudContacted": False,
            "deviceActionExecuted": False,
        },
        "ui": {
            "style": "panda-like",
            "actionsEnabled": False,
            "allowedStatuses": sorted(ALLOWED_STATUSES),
        },
        "legacyEvidence": {
            "source": LEGACY_PATH.name,
            "status": legacy.get("status") if legacy else None,
            "executed": bool(legacy.get("executed")) if legacy else False,
        },
    }


def main(argv: Optional[list[str]] = None) -> None:
    print(json.dumps(snapshot(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
