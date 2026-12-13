"""S2 : enveloppe de lecture seule — aucun test n'agit sur un téléphone."""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import panda_local_connector as connector  # noqa: E402
import panda_readonly_cli as wrapper  # noqa: E402


def report(status="needs_user_data", executed=False):
    return {
        "status": status,
        "ok": False,
        "executed": executed,
        "checkedAt": "2026-11-29T00:24:35Z",
        "reason": "aucune SIM READY prouvée localement",
        "endpoint": {"adbPort": "5038", "readOnly": True},
        "fleet": {"evidenceFresh": True, "adbOnline": 20, "simReady": 0,
                  "readySerials": [], "source": "state/gsm_status.json"},
    }


class PandaReadonlyWrapperTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write_report(self, payload):
        path = self.state / "panda_local_connector.json"
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return path

    def test_view_sans_rapport_reste_needs_user_data_sans_creer_le_rapport(self):
        payload = wrapper.view(self.state, audit=False)
        self.assertEqual(payload["status"], "needs_user_data")
        self.assertFalse(payload["executed"])
        self.assertFalse((self.state / "panda_local_connector.json").exists())

    def test_view_status_invalide_est_ramene_a_needs_user_data(self):
        self.write_report(report(status="live_verified"))
        payload = wrapper.view(self.state, audit=False)
        self.assertEqual(payload["status"], "needs_user_data")
        self.assertIsNone(payload["checkedAt"])

    def test_view_ignore_un_executed_disant_vrai(self):
        self.write_report(report(status="implemented_unverified", executed=True))
        payload = wrapper.view(self.state, audit=False)
        self.assertFalse(payload["executed"])
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["fleet"]["simReady"], 0)

    def test_view_ne_recalcule_pas_le_rapport(self):
        path = self.write_report(report())
        before = path.read_text(encoding="utf-8")
        original = connector.report

        def forbidden(*args, **kwargs):
            raise AssertionError("view() ne doit pas recalculer le rapport")

        connector.report = forbidden
        try:
            payload = wrapper.view(self.state, audit=False)
        finally:
            connector.report = original
        self.assertEqual(path.read_text(encoding="utf-8"), before)
        self.assertEqual(payload["status"], "needs_user_data")

    def test_refresh_explicite_ecrit_le_rapport_local(self):
        (self.state / "gsm_status.json").write_text(json.dumps({
            "checkedAt": "2026-11-29T00:24:10Z", "online": 20,
            "devices": [{"serial": "aaa", "sim_state": "ABSENT"}],
        }), encoding="utf-8")
        payload = wrapper.refresh(self.state)
        self.assertIn(payload["status"], connector.ALLOWED_STATUSES)
        self.assertFalse(payload["executed"])
        self.assertTrue((self.state / "panda_local_connector.json").exists())

    def test_audit_ne_contient_ni_destinataire_ni_contenu_ni_secret(self):
        self.write_report(report())
        payload = wrapper.view(self.state)
        rows = (self.state / "action_audit.jsonl").read_text(encoding="utf-8")
        self.assertIn("panda_readonly_view", rows)
        self.assertIn(payload["status"], rows)
        for secret in ("recipient", "content", "password", "token", "+212"):
            self.assertNotIn(secret, rows)

    def test_texte_hud_est_court_et_sans_action(self):
        text = wrapper.hud_text(report())
        self.assertIn("needs_user_data", text)
        self.assertIn("SIM READY 0", text)
        self.assertIn("aucune action", text)

    def test_source_sans_reseau_sans_executeur_sans_hud_post(self):
        source = (SRC / "panda_readonly_cli.py").read_text(encoding="utf-8")
        for forbidden in ("subprocess", "requests", "urllib", "socket",
                          "POST", "onclick", "touping", "adb shell"):
            self.assertNotIn(forbidden, source)

    def test_cli_par_defaut_affiche_json_sans_refresh(self):
        self.write_report(report())
        original = wrapper.refresh

        def forbidden(*args, **kwargs):
            raise AssertionError("CLI par défaut ne doit pas rafraîchir")

        wrapper.refresh = forbidden
        try:
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                wrapper.main([])
            self.assertIn("needs_user_data", buffer.getvalue())
        finally:
            wrapper.refresh = original


if __name__ == "__main__":
    unittest.main()
