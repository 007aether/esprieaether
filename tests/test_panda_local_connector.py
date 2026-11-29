"""Rabat Panda local : les portes restent fermées, aucun test n'agit sur un device."""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import panda_local_connector as connector  # noqa: E402


def stamp(moment):
    return moment.isoformat(timespec="seconds").replace("+00:00", "Z")


def gsm(ready=True):
    return {
        "status": "live_verified",
        "checkedAt": stamp(datetime.now(timezone.utc)),
        "expiresAt": stamp(datetime.now(timezone.utc) + timedelta(days=7)),
        "online": 1,
        "actionsEnabled": True,
        "devices": [{
            "serial": "aaa",
            "sim_state": "READY" if ready else "ABSENT",
        }],
    }


def approval(action="gsm_send_sms", decided_by="owner", ident="act-ok"):
    return {
        "id": ident,
        "action": action,
        "status": "approved_once",
        "decidedBy": decided_by,
    }


def request(**overrides):
    payload = {
        "action": "gsm_send_sms",
        "serial": "aaa",
        "to": "+212612345678",
        "message": "Test explicite",
    }
    payload.update(overrides)
    return payload


class PandaLocalConnectorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = Path(self.tmp.name)
        (self.state / "gsm_status.json").write_text(
            json.dumps(gsm()), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def prepare(self, payload=None, gsm_status=None, granted=None):
        return connector.prepare(
            payload or request(), gsm_status or gsm(), granted or approval(),
            state_dir=self.state)

    def test_aucun_executeur_ni_lanceur_proprietaire_dans_le_module(self):
        source = (SRC / "panda_local_connector.py").read_text(encoding="utf-8")
        self.assertNotIn("subprocess", source)
        self.assertNotIn("touping", source)
        self.assertNotIn("input text", source)
        self.assertNotIn("am start", source)

    def test_actions_refusees_par_le_proprietaire_restent_bloquees(self):
        for ident in sorted(connector.DENIED_IDS):
            with self.subTest(ident=ident):
                result = self.prepare(request(approvalId=ident))
                self.assertEqual(result["reason"], "owner_denied_action")
                self.assertFalse(result["executed"])
                result = self.prepare(granted=approval(ident=ident))
                self.assertEqual(result["reason"], "owner_denied_action")

    def test_approbation_pour_une_autre_action_bloque(self):
        result = self.prepare(granted=approval(action="gsm_place_call"))
        self.assertEqual(result["reason"], "approval_action_mismatch")

    def test_sans_identifiant_plusieurs_attentes_sont_ambigues(self):
        rows = [
            {"id": "act-a", "action": "gsm_send_sms", "status": "proposed"},
            {"id": "act-b", "action": "gsm_send_sms", "status": "proposed"},
        ]
        (self.state / "action_requests.json").write_text(
            json.dumps(rows), encoding="utf-8")
        result = connector.prepare(request(), gsm(), None, state_dir=self.state)
        self.assertEqual(result["reason"], "approval_missing")

    def test_approbation_deja_donnee_nest_pas_reutilisee_automatiquement(self):
        rows = [approval()]
        (self.state / "action_requests.json").write_text(
            json.dumps(rows), encoding="utf-8")
        result = connector.prepare(request(), gsm(), None, state_dir=self.state)
        self.assertEqual(result["reason"], "approval_missing")

    def test_sim_non_ready_bloque_meme_avec_approbation(self):
        result = self.prepare(gsm_status=gsm(ready=False))
        self.assertEqual(result["reason"], "sim_not_ready")
        self.assertFalse(result["executed"])

    def test_portes_ouvertes_ne_declenchante_aucun_envoi(self):
        result = self.prepare()
        self.assertEqual(result["status"], "implemented_unverified")
        self.assertTrue(result["ready"])
        self.assertFalse(result["sent"])
        self.assertFalse(result["executed"])
        self.assertNotIn("argv", result)
        self.assertNotIn("command", result)
        self.assertFalse(result["endpoint"]["proprietaryLauncherUsed"])
        self.assertFalse(result["endpoint"]["deviceActionExecuted"])

    def test_rapport_ne_dit_jamais_live_verified(self):
        result = connector.report(state_dir=self.state)
        self.assertEqual(result["status"], "implemented_unverified")
        self.assertFalse(result["ok"])
        self.assertFalse(result["executed"])
        self.assertIn("live_verified", result["allowedStatuses"])
        self.assertNotEqual(result["status"], "live_verified")

    def test_rapport_sans_preuve_fraiche_demande_des_donnees(self):
        old = datetime.now(timezone.utc) - timedelta(days=30)
        (self.state / "gsm_status.json").write_text(
            json.dumps({
                "status": "live_verified", "checkedAt": stamp(old),
                "online": 12, "devices": [{"serial": "aaa", "sim_state": "READY"}],
            }), encoding="utf-8")
        result = connector.report(state_dir=self.state)
        self.assertEqual(result["status"], "needs_user_data")
        self.assertEqual(result["fleet"]["simReady"], 0)


if __name__ == "__main__":
    unittest.main()
