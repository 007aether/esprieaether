"""D6 : OpenAI est un cerveau supplémentaire, jamais actif sans clé explicite."""

import importlib.util
from pathlib import Path
from unittest.mock import patch

BASE_DIR = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("ai_router", BASE_DIR / "src" / "ai_router.py")
ai_router = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(ai_router)

import unittest  # noqa: E402


class OpenAIBrainTest(unittest.TestCase):
    def test_brain_is_registered_with_its_own_chain(self):
        brain = ai_router.BRAINS["openai"]
        self.assertTrue(brain["requires_key"])
        self.assertEqual(brain["url"], "https://api.openai.com/v1/chat/completions")
        self.assertIn("aether-openai", ai_router.VIRTUAL_MODELS)
        self.assertEqual(ai_router.CHAINS["aether-openai"][0], "openai")
        self.assertEqual(ai_router.CHAINS["aether-auto"][-1], "openai")

    def test_openai_is_appended_to_every_agent_chain(self):
        for name, chain in ai_router.CHAINS.items():
            self.assertIn("openai", chain, name)
            if name != "aether-openai":
                self.assertNotEqual(chain[0], "openai", name)
        for name, agent in ai_router.AGENT_MODELS.items():
            self.assertIn("openai", agent["chain"], name)

    def test_key_is_read_from_gitignored_state_file(self):
        self.assertEqual(ai_router._OPENAI_KEY_FILE.name, "openai.key")
        self.assertEqual(ai_router._OPENAI_KEY_FILE.parent.name, "state")

    def test_without_key_brain_available_is_false(self):
        with patch.dict(ai_router.BRAINS["openai"], {"key": ""}):
            self.assertFalse(ai_router.brain_available("openai"))

    def test_with_key_brain_can_be_selected(self):
        with patch.dict(ai_router.BRAINS["openai"], {"key": "sk-DUMMY"}), \
             patch.dict(ai_router._state["openai"], {"unhealthy_until": 0.0, "last_request": 0.0}):
            self.assertTrue(ai_router.brain_available("openai"))

    def test_stats_never_expose_the_key(self):
        client = ai_router.app.test_client()
        with patch.dict(ai_router.BRAINS["openai"], {"key": ""}):
            info = client.get("/stats").get_json()["brains"]["openai"]
        self.assertFalse(info["configured"])
        self.assertEqual(info["status"], "needs_user_data")
        self.assertNotIn("key", info)

        with patch.dict(ai_router.BRAINS["openai"], {"key": "sk-SUPER-SECRET-DO-NOT-LEAK"}):
            body = client.get("/stats").get_data(as_text=True)
            info = client.get("/stats").get_json()["brains"]["openai"]
        self.assertTrue(info["configured"])
        self.assertEqual(info["status"], "implemented_unverified")
        self.assertNotIn("sk-SUPER-SECRET-DO-NOT-LEAK", body)

    def test_model_list_exposes_the_dedicated_virtual_model(self):
        models = [m["id"] for m in ai_router.app.test_client().get("/v1/models").get_json()["data"]]
        self.assertIn("aether-openai", models)


if __name__ == "__main__":
    unittest.main()
