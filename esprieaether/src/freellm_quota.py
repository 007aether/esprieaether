#!/usr/bin/env python3
"""D14 — لقطة قراءة فقط من FreeLLMAPI المحلي (:31415)، بلا سرّ ولا فعل.

الحالة `live_verified` كتعني غير أننا قرأنا اليوم من البوابة المحلية؛ ما كنقولش
«رصيد متبقّي» إلا إلا كانت البوابة كتعطي سقف صريح. المفتاح كيجي غير من
`state/freellmapi.key` أو `FREELLMAPI_KEY`، وكيبقى فالذاكرة داخل هاد الوحدة.
"""

from __future__ import annotations

import json
import os
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / "state"
KEY_FILE = STATE_DIR / "freellmapi.key"
BASE_URL = os.getenv("FREE_LLM_BASE_URL", "http://127.0.0.1:31415").rstrip("/")
DEV_MODEL = "gemini-flash-lite"
CACHE_TTL = 60.0
ALLOWED_STATUSES = frozenset({
    "live_verified", "implemented_unverified", "not_available", "needs_user_data",
})

_CACHE: dict[str, dict[str, Any]] = {}
_CACHE_AT: dict[str, float] = {}


def _stamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _key() -> str:
    env_key = os.getenv("FREELLMAPI_KEY", "")
    if isinstance(env_key, str) and env_key.strip():
        return env_key.strip()
    try:
        return KEY_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _fetch_json(path: str, key: str) -> dict[str, Any]:
    """GET محلي فقط؛ ما كنكتبش المفتاح فالسجل ولا فالاستثناءات."""
    req = urllib.request.Request(
        BASE_URL + path,
        headers={"Authorization": "Bearer " + key, "Accept": "application/json"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("unexpected_payload")
    return payload


def _get(path: str, key: str) -> dict[str, Any]:
    """تخزين مؤقت في الذاكرة فقط (60s) حتى ما نضربش البوابة كل ثانية."""
    now = time.monotonic()
    if path in _CACHE and now - _CACHE_AT.get(path, 0.0) <= CACHE_TTL:
        return _CACHE[path]
    payload = _fetch_json(path, key)
    _CACHE[path] = payload
    _CACHE_AT[path] = now
    return payload


def _fallback(status: str, reason: str, configured: bool = False) -> dict[str, Any]:
    return {
        "program": "FreeLLMAPI",
        "status": status,
        "reason": reason,
        "keyConfigured": configured,
        "secretExposed": False,
        "executed": False,
        "deviceActionExecuted": False,
        "contactedLocalGateway": False,
        "contactedExternalNetwork": False,
        "writePerformed": False,
        "checkedAt": _stamp(),
    }


def snapshot() -> dict[str, Any]:
    """رصيد الاستخدام وعدد الموديلات المتاحة؛ لا كتابة ولا أمر ولا مفتاح خارج."""
    key = _key()
    if not key:
        return _fallback("needs_user_data", "no_local_key", False)
    try:
        usage = _get("/v1/usage", key)
        models = _get("/v1/models", key)
    except Exception as exc:  # نوع الاستثناء فقط، بلا رسالة ولا عنوان ولا مفتاح
        return _fallback("not_available", "local_gateway_" + type(exc).__name__, True)

    rows = models.get("data")
    if not isinstance(rows, list) or not isinstance(usage.get("tokens"), int):
        return _fallback("not_available", "unexpected_gateway_payload", True)

    available_ids = sorted(
        str(row.get("id")) for row in rows
        if isinstance(row, dict) and row.get("available") is True and row.get("id")
    )
    unavailable = Counter(
        str(row.get("unavailable_reason") or "unknown")
        for row in rows if isinstance(row, dict) and row.get("available") is not True
    )
    caps = usage.get("byKey")
    cap_advertised = any(
        isinstance(row, dict) and row.get("tokenCap") is not None
        for row in caps
    ) if isinstance(caps, list) else False

    return {
        "program": "FreeLLMAPI",
        "status": "live_verified",
        "reason": "fresh_local_gateway_read",
        "keyConfigured": True,
        "secretExposed": False,
        "executed": False,
        "deviceActionExecuted": False,
        "contactedLocalGateway": True,
        "contactedExternalNetwork": False,
        "writePerformed": False,
        "checkedAt": _stamp(),
        "usage": {
            "month": usage.get("month"),
            "resetsAt": usage.get("resetsAt"),
            "requests": usage.get("requests"),
            "tokens": usage.get("tokens"),
            "byPlatform": usage.get("byPlatform") if isinstance(usage.get("byPlatform"), list) else [],
            "capAdvertised": cap_advertised,
            "remainingTokens": None,
            "remainingStatus": "unknown_no_cap_advertised" if not cap_advertised else "cap_present_not_computed",
        },
        "models": {
            "total": len(rows),
            "available": len(available_ids),
            "unavailable": len(rows) - len(available_ids),
            "unavailableReasons": dict(unavailable.most_common()),
            "availableIds": available_ids,
            "devModel": DEV_MODEL,
            "devModelAvailable": DEV_MODEL in available_ids,
        },
        "verification": {
            "status": "live_verified",
            "note": "قراءة محلية حديثة من :31415؛ الرصيد المستهلك معروف، والمتبقّي غير مُعلن من البوابة.",
        },
    }


def main() -> None:
    print(json.dumps(snapshot(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
