"""D14 : lire FreeLLMAPI en local, sans clé exposée ni action."""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

BASE_DIR = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "freellm_quota", BASE_DIR / "src" / "freellm_quota.py"
)
freellm_quota = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(freellm_quota)

USAGE = {
    "object": "usage", "month": "2026-11", "resetsAt": "2026-12-01T00:00:00.000Z",
    "requests": 2440, "tokens": 38512210,
    "byPlatform": [
        {"platform": "kilo", "requests": 1548, "tokens": 37382520},
        {"platform": "nvidia", "requests": 411, "tokens": 570775},
    ],
    "byKey": [{"keyId": 2, "platform": "kilo", "tokenCap": None}],
}
MODELS = {"object": "list", "data": [
    {"id": "gemini-flash-lite", "available": True},
    {"id": "claude-sonnet-4-5", "available": True},
    {"id": "gemini-3.8-flash", "available": False, "unavailable_reason": "no_key"},
]}


def _fetch(path, key):
    return json.loads(json.dumps(USAGE if path == "/v1/usage" else MODELS))


class FreeLLMQuotaTest(unittest.TestCase):
    def setUp(self):
        self._cache = patch.object(freellm_quota, "_CACHE", {})
        self._cache_at = patch.object(freellm_quota, "_CACHE_AT", {})
        self._cache.start()
        self._cache_at.start()
        self.addCleanup(self._cache_at.stop)
        self.addCleanup(self._cache.stop)

    def test_no_key_stays_needs_user_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(freellm_quota, "KEY_FILE", Path(tmp) / "absent.key"), \
                 patch.dict(os.environ, {"FREELLMAPI_KEY": ""}, clear=False):
                out = freellm_quota.snapshot()
        self.assertEqual(out["status"], "needs_user_data")
        self.assertFalse(out["keyConfigured"])
        self.assertFalse(out["contactedLocalGateway"])
        self.assertIn(out["status"], freellm_quota.ALLOWED_STATUSES)

    def test_live_snapshot_counts_tokens_and_available_models(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "freellmapi.key"
            key.write_text("sk-DUMMY-FREELLM-SECRET\n", encoding="utf-8")
            with patch.object(freellm_quota, "KEY_FILE", key), \
                 patch.dict(os.environ, {"FREELLMAPI_KEY": ""}, clear=False), \
                 patch.object(freellm_quota, "_fetch_json", side_effect=_fetch):
                out = freellm_quota.snapshot()
        self.assertEqual(out["status"], "live_verified")
        self.assertTrue(out["contactedLocalGateway"])
        self.assertFalse(out["contactedExternalNetwork"])
        self.assertEqual(out["usage"]["tokens"], 38512210)
        self.assertEqual(out["usage"]["requests"], 2440)
        self.assertIsNone(out["usage"]["remainingTokens"])
        self.assertEqual(out["usage"]["remainingStatus"], "unknown_no_cap_advertised")
        self.assertEqual(out["models"]["total"], 3)
        self.assertEqual(out["models"]["available"], 2)
        self.assertEqual(out["models"]["unavailableReasons"], {"no_key": 1})
        self.assertTrue(out["models"]["devModelAvailable"])
        self.assertNotIn("sk-DUMMY-FREELLM-SECRET", json.dumps(out, ensure_ascii=False))
        self.assertFalse(out["secretExposed"])

    def test_gateway_error_never_leaks_message_or_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "freellmapi.key"
            key.write_text("sk-DUMMY-FREELLM-SECRET\n", encoding="utf-8")
            with patch.object(freellm_quota, "KEY_FILE", key), \
                 patch.dict(os.environ, {"FREELLMAPI_KEY": ""}, clear=False), \
                 patch.object(freellm_quota, "_fetch_json",
                              side_effect=OSError("sk-DUMMY-FREELLM-SECRET at url")):
                out = freellm_quota.snapshot()
        self.assertEqual(out["status"], "not_available")
        self.assertIn("OSError", out["reason"])
        self.assertNotIn("sk-DUMMY-FREELLM-SECRET", json.dumps(out, ensure_ascii=False))

    def test_cache_avoids_polling_gateway_every_second(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "freellmapi.key"
            key.write_text("sk-DUMMY\n", encoding="utf-8")
            with patch.object(freellm_quota, "KEY_FILE", key), \
                 patch.dict(os.environ, {"FREELLMAPI_KEY": ""}, clear=False), \
                 patch.object(freellm_quota, "_fetch_json", side_effect=_fetch) as fetch:
                freellm_quota.snapshot()
                freellm_quota.snapshot()
        self.assertEqual(fetch.call_count, 2)

    def test_source_is_readonly_loopback_get_only(self):
        source = (BASE_DIR / "src" / "freellm_quota.py").read_text(encoding="utf-8")
        self.assertIn('method="GET"', source)
        self.assertIn("127.0.0.1:31415", source)
        for forbidden in ("POST", "write_text", "subprocess", "touping", "adb shell",
                          "openai.key", ".env"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
