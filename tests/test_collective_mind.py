"""D6 : العقل الجماعي قراءة محلية، بلا مفتاح مسرّب ولا ادّعاء live_verified."""

import importlib.util
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

BASE_DIR = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "collective_mind", BASE_DIR / "src" / "collective_mind.py"
)
collective_mind = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(collective_mind)


class CollectiveMindTest(unittest.TestCase):
    def test_without_key_stays_needs_user_data(self):
        with patch.object(collective_mind, "OPENAI_KEY_FILE", Path(tempfile.gettempdir()) / "absent.key"), \
             patch.dict(os.environ, {"OPENAI_API_KEY": ""}, clear=False):
            out = collective_mind.snapshot()
        self.assertEqual(out["status"], "needs_user_data")
        self.assertEqual(out["brains"]["openai"]["status"], "needs_user_data")
        self.assertFalse(out["brains"]["openai"]["configured"])
        self.assertEqual(out["brains"]["openai"]["evidence"], "no_key")
        self.assertFalse(out["executed"])
        self.assertFalse(out["networkContacted"])

    def test_key_present_is_unverified_not_live(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "openai.key"
            key.write_text("sk-DUMMY-NOT-REAL\n", encoding="utf-8")
            with patch.object(collective_mind, "OPENAI_KEY_FILE", key), \
                 patch.dict(os.environ, {"OPENAI_API_KEY": ""}, clear=False), \
                 patch.object(collective_mind, "VERIFICATION_FILE", Path(tmp) / "none.json"):
                out = collective_mind.snapshot()
        self.assertEqual(out["status"], "implemented_unverified")
        self.assertNotEqual(out["status"], "live_verified")
        self.assertTrue(out["brains"]["openai"]["configured"])

    def test_secret_value_never_appears_in_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "openai.key"
            key.write_text("sk-SUPER-SECRET-DO-NOT-LEAK", encoding="utf-8")
            with patch.object(collective_mind, "OPENAI_KEY_FILE", key), \
                 patch.dict(os.environ, {"OPENAI_API_KEY": ""}, clear=False):
                dumped = json.dumps(collective_mind.snapshot(), ensure_ascii=False)
        self.assertNotIn("sk-SUPER-SECRET-DO-NOT-LEAK", dumped)
        self.assertFalse(collective_mind.snapshot()["brains"]["openai"]["secretExposed"])

    def test_fresh_verification_still_never_live_verified(self):
        fresh = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        with tempfile.TemporaryDirectory() as tmp:
            key = Path(tmp) / "openai.key"
            key.write_text("sk-DUMMY", encoding="utf-8")
            proof = Path(tmp) / "proof.json"
            proof.write_text(json.dumps({"checkedAt": fresh, "provider": "openai"}), encoding="utf-8")
            with patch.object(collective_mind, "OPENAI_KEY_FILE", key), \
                 patch.object(collective_mind, "VERIFICATION_FILE", proof), \
                 patch.dict(os.environ, {"OPENAI_API_KEY": ""}, clear=False):
                out = collective_mind.snapshot()
        self.assertEqual(out["status"], "implemented_unverified")
        self.assertNotIn(out["status"], ("live_verified",))

    def test_expired_verification_is_reported_as_expired(self):
        old = (datetime.now(timezone.utc) - timedelta(days=9)).isoformat(timespec="seconds").replace("+00:00", "Z")
        with tempfile.TemporaryDirectory() as tmp:
            proof = Path(tmp) / "proof.json"
            proof.write_text(json.dumps({"checkedAt": old}), encoding="utf-8")
            with patch.object(collective_mind, "VERIFICATION_FILE", proof):
                self.assertEqual(collective_mind._openai_evidence(), "expired_local_verification")

    def test_real_agent_and_robot_registries_are_counted(self):
        out = collective_mind.snapshot()
        self.assertEqual(out["agents"]["count"], len(out["agents"]["names"]))
        for name in ("security", "research", "quality", "evolve", "general"):
            self.assertIn(name, out["agents"]["names"])
        self.assertEqual(out["agents"]["source"], "orchestrator.py")
        self.assertEqual(out["robots"]["source"], "robots_system.py")
        self.assertGreater(out["robots"]["count"], 0)
        self.assertEqual(out["robots"]["count"], sum(out["robots"]["bySystem"].values()))
        self.assertTrue(out["agents"]["connectedToGuardian"])
        self.assertTrue(out["robots"]["connectedToGuardian"])
        self.assertTrue(out["guardian"]["allAgentsVisible"])
        self.assertTrue(out["guardian"]["openaiWiredIntoAllAgents"])

    def test_obsidian_notes_are_counted_without_reading_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            (vault / "Brains").mkdir(parents=True)
            (vault / "_Index.md").write_text("# test", encoding="utf-8")
            (vault / "Brains" / "openai.md").write_text("# test", encoding="utf-8")
            with patch.dict(os.environ, {"OBSIDIAN_VAULT_DIR": str(vault)}, clear=False):
                out = collective_mind.snapshot()
        self.assertEqual(out["obsidian"]["noteCount"], 2)
        self.assertTrue(out["obsidian"]["vaultAvailable"])
        self.assertEqual(out["obsidian"]["role"], "local_knowledge_only")
        self.assertFalse(out["obsidian"]["networkContacted"])

    def test_statuses_stay_in_allowed_set(self):
        out = collective_mind.snapshot()
        allowed = set(collective_mind.ALLOWED_STATUSES)
        self.assertIn(out["status"], allowed)
        self.assertIn(out["brains"]["openai"]["status"], allowed)

    def test_snapshot_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp)
            with patch.object(collective_mind, "STATE_DIR", empty), \
                 patch.object(collective_mind, "OPENAI_KEY_FILE", empty / "openai.key"), \
                 patch.object(collective_mind, "VERIFICATION_FILE", empty / "proof.json"):
                collective_mind.snapshot()
                collective_mind.snapshot()
            self.assertEqual(list(empty.iterdir()), [])

    def test_source_has_no_network_no_executor_no_secret_write(self):
        source = (BASE_DIR / "src" / "collective_mind.py").read_text(encoding="utf-8")
        for forbidden in ("subprocess", "urllib", "requests", "socket", "POST", "onclick",
                          "write_text", "touping", "adb shell"):
            self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
