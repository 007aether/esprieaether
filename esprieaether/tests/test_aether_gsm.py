"""D4 : AETHER-GSM reste une lecture locale, sans exécuteur ni action device."""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import aether_gsm  # noqa: E402


def stamp(moment):
    return moment.isoformat(timespec="seconds").replace("+00:00", "Z")


def gsm(ready=True, checked=None):
    at = checked or datetime.now(timezone.utc)
    return {
        "status": "live_verified",
        "checkedAt": stamp(at),
        "online": 2,
        "adbPort": "5038",
        "devices": [
            {"serial": "aaa", "model": "S1", "sim_state": "READY" if ready else "ABSENT",
             "battery_level": 91, "root": False, "termux": False},
            {"serial": "bbb", "model": "S2", "sim_state": "ABSENT",
             "battery_level": 64, "root": False, "termux": False},
        ],
    }


class AetherGsmTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = Path(self.tmp.name)
        self.report = self.state / "gsm_status.json"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, payload):
        self.report.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    def test_fresh_evidence_gives_honest_status_and_no_action(self):
        self.write(gsm())
        out = aether_gsm.snapshot(self.state)
        self.assertEqual(out["program"], "AETHER-GSM")
        self.assertEqual(out["status"], "implemented_unverified")
        self.assertFalse(out["ok"])
        self.assertFalse(out["executed"])
        self.assertEqual(out["fleet"]["online"], 2)
        self.assertEqual(out["fleet"]["simReady"], 1)
        self.assertEqual(out["fleet"]["readySerials"], ["aaa"])
        self.assertEqual(out["fleet"]["total"], 2)
        self.assertTrue(out["fleet"]["evidenceFresh"])

    def test_stale_evidence_never_becomes_live_verified(self):
        old = datetime.now(timezone.utc) - timedelta(days=8)
        self.write(gsm(checked=old))
        out = aether_gsm.snapshot(self.state)
        self.assertEqual(out["status"], "needs_user_data")
        self.assertNotIn(out["status"], ("live_verified",))
        self.assertFalse(out["fleet"]["evidenceFresh"])
        self.assertEqual(out["fleet"]["devices"], [])
        self.assertEqual(out["fleet"]["simReady"], 0)

    def test_missing_evidence_is_needs_user_data(self):
        out = aether_gsm.snapshot(self.state)
        self.assertEqual(out["status"], "needs_user_data")
        self.assertIsNone(out["checkedAt"])
        self.assertEqual(out["fleet"]["total"], 0)

    def test_no_sim_ready_still_has_zero_ready_serials(self):
        self.write(gsm(ready=False))
        out = aether_gsm.snapshot(self.state)
        self.assertEqual(out["fleet"]["simReady"], 0)
        self.assertEqual(out["fleet"]["readySerials"], [])

    def test_ui_has_no_action_capability(self):
        self.write(gsm())
        out = aether_gsm.snapshot(self.state)
        self.assertEqual(out["ui"]["style"], "panda-like")
        self.assertFalse(out["ui"]["actionsEnabled"])
        self.assertTrue(out["endpoint"]["readOnly"])
        self.assertFalse(out["endpoint"]["cloudContacted"])
        self.assertFalse(out["endpoint"]["deviceActionExecuted"])
        allowed = set(aether_gsm.ALLOWED_STATUSES)
        self.assertIn(out["status"], allowed)

    def test_source_has_no_executor_no_network_no_ui_post(self):
        source = (SRC / "aether_gsm.py").read_text(encoding="utf-8")
        for forbidden in ("subprocess", "requests", "urllib", "socket",
                          "POST", "onclick", "touping", "adb shell", "send_sms"):
            self.assertNotIn(forbidden, source)

    def test_snapshot_does_not_write_any_file(self):
        self.write(gsm())
        before = self.report.read_text(encoding="utf-8")
        aether_gsm.snapshot(self.state)
        self.assertEqual(self.report.read_text(encoding="utf-8"), before)
        self.assertFalse((self.state / "aether_gsm.json").exists())

    def test_cli_prints_json_only(self):
        self.write(gsm())
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            aether_gsm.main([])
        out = json.loads(buffer.getvalue())
        self.assertEqual(out["program"], "AETHER-GSM")
        self.assertFalse(out["executed"])


if __name__ == "__main__":
    unittest.main()
