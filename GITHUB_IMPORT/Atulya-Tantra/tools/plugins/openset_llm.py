"""J184/J204 — معرفة محلية بمحرك openset-llm، بلا شبكة.

المعلومات من ملفات JSON محلية مخزّنة بعد قراءة GitHub وREADME/install.sh
ومن التحقق الحي للمحرك والموديل فـWSL. الإجابات حتمية (بلا نموذج) وتقول
الحالة كما هي: «مُتحقق منه حياً» إلا بEvidence محفوظة فملف الحالة.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from dataclasses import dataclass
from pathlib import Path

_LOCAL_SRC = Path(__file__).resolve().parents[4] / "esprieaether" / "src"
if str(_LOCAL_SRC) not in sys.path:
    sys.path.insert(0, str(_LOCAL_SRC))

from pc_gateway import _scrub  # noqa: E402

_META = Path(__file__).with_name("openset_llm.json")
_STATE = Path(__file__).resolve().parents[4] / "esprieaether" / "state" / "openset_llm_install.json"
_ENGINE = r"openset[-\s]*llm"
_WHAT = re.compile(rf"^(?:شنو\s+هو|ما\s+هو|what\s+is)\s+{_ENGINE}\s*[.!?؟]?$", re.I)
_HOW = re.compile(rf"^(?:كيفاش|كيف|how)\s+(?:نستعمل|نشغّل|كيخدم|to\s+run|run)\s+{_ENGINE}\s*[.!?؟]?$", re.I)
_STATUS = re.compile(
    rf"^(?:"
    rf"(?:شنو\s+حالة|حالة|status|kifach\s+kayn\s+l\s+7al)\s+(?:تثبيت\s+)?{_ENGINE}"
    rf"|(?:واش\s+)?(?:تحمّل|تحمل|جاهز|كيتحمّل|كمّل)\s+(?:الموديل|النموذج|الـ?تحميل)"
    rf"|فين\s+وصل\s+(?:الـ?تحميل|الموديل|النموذج)"
    rf"|شنو\s+حالة\s+(?:الـ?تحميل|الموديل|النموذج)"
    rf"|كمّل\s+التحميل"
    rf")\s*(?:{_ENGINE})?\s*[.!?؟]?$",
    re.I,
)


@dataclass(frozen=True)
class OpenSetIntent:
    kind: str


def match_intent(text: str) -> OpenSetIntent | None:
    value = " ".join(str(text or "").strip().split())
    if not value:
        return None
    if _WHAT.fullmatch(value):
        return OpenSetIntent("what")
    if _HOW.fullmatch(value):
        return OpenSetIntent("how")
    if _STATUS.fullmatch(value):
        return OpenSetIntent("status")
    return None


def _read() -> dict:
    return json.loads(_META.read_text(encoding="utf-8"))


def _human_bytes(value: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GB"


def _eta_text(path: str, have: int, expected: int) -> str:
    """تقدير صادق من أول سطر «attempt have=...» فسجل التحميل، بلا شبكة."""
    if not path or have <= 0 or have >= expected:
        return ""
    try:
        lines = Path(str(path) + ".log").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    for line in lines:
        match = re.match(r"^(\S+)\s+attempt=\d+\shave=(\d+)$", line.strip())
        if not match:
            continue
        try:
            started = datetime.fromisoformat(match.group(1))
            base_bytes = int(match.group(2))
        except ValueError:
            return ""
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        seconds = (datetime.now(timezone.utc) - started).total_seconds()
        if seconds <= 0 or have <= base_bytes:
            return ""
        rate = (have - base_bytes) / seconds
        if rate <= 0:
            return ""
        remaining = (expected - have) / rate
        return (
            f" | السرعة ~{_human_bytes(int(rate))}/ث، "
            f"الوقت المقدّر الباقي ~{int(remaining // 3600)}س {int((remaining % 3600) // 60)}د"
        )
    return ""


def _status_text() -> str:
    """حالة التثبيت من ملف حالة محلي + حجم الملف على القرص، بلا شبكة."""
    try:
        state = json.loads(_STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError):
        return "ما عنديش ملف حالة محلي على تثبيت openset-llm دابا."
    engine = bool(state.get("engineInstalled"))
    distro = _scrub(str(state.get("wslDistro") or "-"))
    version = _scrub(str(state.get("engineVersion") or "-"))
    expected = int(state.get("expectedBytes") or 0)
    path_value = state.get("downloadPath")
    have = 0
    if isinstance(path_value, str) and path_value:
        try:
            have = int(Path(path_value).stat().st_size)
        except OSError:
            have = 0
    pct = (100.0 * have / expected) if expected else 0.0
    model = bool(state.get("modelInstalled")) or (bool(expected) and have >= expected)
    live = bool(state.get("endpointLive"))
    endpoint = _scrub(str(state.get("endpointBaseUrl") or "http://127.0.0.1:8080/v1"))
    return (
        f"حالة openset-llm عندنا: WSL `{distro}`، المحرك "
        f"{'مثبّت' if engine else 'غير مثبّت'} ({version})، "
        f"الموديل {'جاهز' if model else 'كيتحمّل'} "
        f"({_human_bytes(have)} / {_human_bytes(expected)}، {pct:.1f}%)"
        f"{'' if model else _eta_text(str(path_value or ''), have, expected)}.\n"
        f"الـAPI على {endpoint}: "
        f"{'مُتحقق منه حياً' if live else 'ما تحققش حياً، وما بدّلتش موديل أتوليا'}.\n"
        f"ملاحظة: {_scrub(str(state.get('note') or ''))}"
    )


def execute_intent(intent: OpenSetIntent) -> str:
    """نصّ صادق من الملف المحلي غير، ما كيقولش إن المحرك شغّال دابا."""
    if intent.kind == "status":
        return _status_text()
    try:
        data = _read()
    except (OSError, ValueError, json.JSONDecodeError):
        return "ما عنديش معلومات محلية مؤكدة على openset-llm دابا."
    repo = _scrub(str(data.get("repo") or "opensetlabs/openset-llm"))
    url = _scrub(str(data.get("url") or ""))
    note = _scrub(str(data.get("note") or ""))
    if intent.kind == "what":
        summary = _scrub(str(data.get("summary") or "")) or "-"
        return (
            f"{repo}: {summary}\n"
            f"الرخصة: {_scrub(str(data.get('license') or '-'))} | الإصدار: "
            f"{_scrub(str(data.get('release') or '-'))}\n"
            f"الرابط: {url}\n"
            f"ملاحظة: {note}"
        )
    if intent.kind == "how":
        endpoint = data.get("endpointProposal") or {}
        base = _scrub(str(endpoint.get("baseUrl") or "http://127.0.0.1:8080/v1"))
        model = _scrub(str(endpoint.get("model") or "openset-llm"))
        claims = data.get("claimsFromRepo") or []
        requirements = "؛ ".join(_scrub(str(item)) for item in claims[:3]) or "-"
        installed = bool(data.get("installed"))
        prefix = (
            "الطريقة المُفعّلة والمُتحقق منها"
            if installed else "الطريقة المقترحة (مازال ما فعّلتها)"
        )
        suffix = (
            "المحرك والموديل مثبتان ومربوط بهما أتوليا؛ "
            if installed else "ما نزّلتش الموديل ولا بدّلت إعدادات النموذج الحي؛ "
        )
        return (
            prefix + ": "
            "Linux/WSL2 → clone → install.sh → serve، والـAPI يولي فـ" + base + " بـmodel=" + model + ".\n"
            "المتطلبات من التوثيق: " + requirements + ".\n"
            + suffix + note
        )
    return note or "ما فهمتش السؤال على openset-llm."
