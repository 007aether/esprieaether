"""D28 — FreeLLM local sert de cerveau à Hermes (long contexte), sans clé exposée."""
import importlib.util
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("ai_router_hermes", BASE_DIR / "src" / "ai_router.py")
ai_router = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(ai_router)


class HermesBrainTest(unittest.TestCase):
    def test_hermes_chain_starts_with_both_freellm_aliases_and_ends_with_openai(self):
        chain = ai_router.CHAINS["aether-hermes"]
        self.assertEqual(chain[0], "freellmapi")
        self.assertEqual(chain[1], "freellmapi-router")
        self.assertEqual(chain[2], "openset-local")
        self.assertEqual(chain[-1], "openai")
        self.assertIn("aether-hermes", ai_router.VIRTUAL_MODELS)

    def test_second_freellm_alias_uses_same_file_key_and_free_router_model(self):
        brain = ai_router.BRAINS["freellmapi-router"]
        self.assertEqual(brain["url"], "http://127.0.0.1:31415/v1/chat/completions")
        self.assertEqual(brain["model"], "free-router")
        self.assertEqual(brain["key"], ai_router.BRAINS["freellmapi"]["key"])

    def test_freellm_brain_uses_loopback_gateway_and_file_key(self):
        brain = ai_router.BRAINS["freellmapi"]
        self.assertEqual(brain["url"], "http://127.0.0.1:31415/v1/chat/completions")
        self.assertEqual(brain["model"], "gemini-flash-lite")
        on_disk = (BASE_DIR / "state" / "freellmapi.key").read_text(encoding="utf-8").strip()
        self.assertTrue(on_disk)
        self.assertEqual(brain["key"], on_disk)

    def test_second_alias_is_available_when_first_is_in_cooldown(self):
        import time

        state = ai_router._state["freellmapi"]
        old = state["unhealthy_until"]
        try:
            state["unhealthy_until"] = time.time() + 60
            self.assertFalse(ai_router.brain_available("freellmapi"))
            self.assertTrue(ai_router.brain_available("freellmapi-router"))
        finally:
            state["unhealthy_until"] = old

    def test_no_secret_in_public_surfaces(self):
        key = ai_router.BRAINS["freellmapi"]["key"]
        self.assertNotIn(key, repr(ai_router.CHAINS))
        self.assertNotIn(key, repr(ai_router.VIRTUAL_MODELS))
        for state in ai_router._state.values():
            self.assertNotIn("key", state)
            self.assertNotIn(key, repr(state))


if __name__ == "__main__":
    unittest.main()
