#!/usr/bin/env python3
"""العقل الجماعي — قراءة محلية فقط، بلا شبكة ولا مفتاح ولا فعل جهاز.

D6: OpenAI كعقل إضافي فـEsprieAether، وكل الوكلاء والروبوتات كيظهرو فـSSE ديال
الحارس، وObsidian كيقرا كمعرفة محلية. هاد الوحدة ما كتعطي never live_verified:
أي عقل بلا دليل حديث يبقى needs_user_data، وبمفتاح بلا تحقق يبقى
implemented_unverified.
"""

from __future__ import annotations

import ast
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
STATE_DIR = ROOT / "state"
OPENAI_KEY_FILE = STATE_DIR / "openai.key"
ORCHESTRATOR_FILE = SRC / "orchestrator.py"
ROBOTS_FILE = ROOT / "robots" / "robots_system.py"
VERIFICATION_FILE = STATE_DIR / "local_brain_verification.json"
ALLOWED_STATUSES = frozenset({
    "live_verified", "implemented_unverified", "not_available", "needs_user_data",
})
FRESH_WINDOW = timedelta(days=7)


def _stamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _dict_node(path: Path, name: str) -> ast.Dict | None:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return None
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict):
            if any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
                return node.value
    return None


def _string_keys(node: ast.Dict | None) -> list[str]:
    if node is None:
        return []
    return [k.value for k in node.keys
            if isinstance(k, ast.Constant) and isinstance(k.value, str)]


def _agents() -> list[str]:
    """الأسماء من سجل الوكلاء الحقيقي، بلا استيراد ولا تشغيل للخادم."""
    return sorted(_string_keys(_dict_node(ORCHESTRATOR_FILE, "AGENTS")))


def _robots_by_system() -> dict[str, int]:
    node = _dict_node(ROBOTS_FILE, "ROBOTS")
    if node is None:
        return {}
    result: dict[str, int] = {}
    for value in node.values:
        try:
            row = ast.literal_eval(value)
        except (ValueError, TypeError, SyntaxError):
            continue
        if isinstance(row, dict):
            system = str(row.get("system") or "unknown")
            result[system] = result.get(system, 0) + 1
    return dict(sorted(result.items()))


def _openai_key_present() -> bool:
    """وجود المفتاح فقط؛ القيمة ما كتخرجش من هاد الوحدة ولا كتسجّل."""
    env_key = os.getenv("OPENAI_API_KEY", "")
    if isinstance(env_key, str) and env_key.strip():
        return True
    try:
        return bool(OPENAI_KEY_FILE.read_text(encoding="utf-8").strip())
    except OSError:
        return False


def _openai_evidence() -> str:
    try:
        row = VERIFICATION_FILE.read_text(encoding="utf-8")
    except OSError:
        return "no_local_verification"
    try:
        import json
        data = json.loads(row)
    except ValueError:
        return "no_local_verification"
    checked = data.get("checkedAt") or data.get("verifiedAt") if isinstance(data, dict) else None
    if not isinstance(checked, str):
        return "no_local_verification"
    try:
        moment = datetime.fromisoformat(checked.replace("Z", "+00:00"))
    except ValueError:
        return "no_local_verification"
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    now = datetime.now(timezone.utc)
    if moment > now + timedelta(minutes=5) or now - moment > FRESH_WINDOW:
        return "expired_local_verification"
    return "fresh_local_evidence_unreviewed"


def _router_openai_wired() -> bool:
    """D8 : تأكيد قراءة فقط أن OpenAI مُضافة لكل سلاسل الوكلاء."""
    try:
        source = (SRC / "ai_router.py").read_text(encoding="utf-8")
    except OSError:
        return False
    return "wire_openai_everywhere()" in source and '"openai"' in source


def _obsidian() -> dict[str, Any]:
    vault = Path(os.getenv(
        "OBSIDIAN_VAULT_DIR", str(Path.home() / "ObsidianVault" / "EsprieAether")
    ))
    available = vault.is_dir()
    notes = 0
    if available:
        try:
            notes = sum(1 for _ in vault.glob("**/*.md"))
        except OSError:
            notes = 0
    return {
        "vaultAvailable": available,
        "noteCount": notes,
        "role": "local_knowledge_only",
        "networkContacted": False,
    }


def snapshot() -> dict[str, Any]:
    """لقطة صادقة للعقل الجماعي؛ لا كتابة، لا اتصال، لا فعل."""
    configured = _openai_key_present()
    evidence = _openai_evidence() if configured else "no_key"
    # دليل قديم أو غير مراجع ما كيرفعش الحالة لـlive_verified.
    status = "implemented_unverified" if configured else "needs_user_data"
    agents = _agents()
    robots = _robots_by_system()
    return {
        "program": "ESPRIEAETHER",
        "name": "العقل الجماعي",
        "status": status,
        "executed": False,
        "networkContacted": False,
        "deviceActionExecuted": False,
        "viewedAt": _stamp(),
        "allowedStatuses": sorted(ALLOWED_STATUSES),
        "brains": {
            "openai": {
                "label": "OpenAI — عقل إضافي",
                "virtualModel": "aether-openai",
                "configured": configured,
                "status": status,
                "evidence": evidence,
                "secretExposed": False,
            },
        },
        "guardian": {
            "panel": "الحارس · نشاط محلي (SSE 1 ثانية)",
            "transport": "local_sse",
            "readOnly": True,
            "allAgentsVisible": bool(agents),
            "allRobotsVisible": bool(robots),
            "openaiWiredIntoAllAgents": _router_openai_wired(),
        },
        "agents": {
            "count": len(agents),
            "names": agents,
            "source": ORCHESTRATOR_FILE.name,
            "connectedToGuardian": bool(agents),
        },
        "robots": {
            "count": sum(robots.values()),
            "bySystem": robots,
            "source": ROBOTS_FILE.name,
            "connectedToGuardian": bool(robots),
        },
        "obsidian": _obsidian(),
        "verification": {
            "status": status,
            "note": "لا live_verified من هاد الوحدة؛ التفعيل كيحتاج مفتاح وتحقق جديد.",
        },
    }


def main() -> None:
    import json
    print(json.dumps(snapshot(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
