"""D23 — le routeur local commence par openset-llm, sans clé ni secret."""
import importlib.util
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "ai_router_openset", BASE_DIR / "src" / "ai_router.py"
)
ai_router = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(ai_router)


class OpensetRouterTest(unittest.TestCase):
    def test_openset_is_first_local_brain(self):
        brain = ai_router.BRAINS["openset-local"]
        self.assertEqual(brain["url"], "http://127.0.0.1:8080/v1/chat/completions")
        self.assertEqual(brain["model"], "openset-llm")
        self.assertIsNone(brain["key"])
        self.assertEqual(ai_router.CHAINS["aether-auto"][0], "openset-local")
        self.assertEqual(ai_router.CHAINS["aether-local"][0], "openset-local")

    def test_router_keeps_openai_last_and_never_leaks_a_key(self):
        self.assertEqual(ai_router.CHAINS["aether-auto"][-1], "openai")
        self.assertNotIn("sk-", repr(ai_router.CHAINS))
        self.assertNotIn("sk-", repr(ai_router.BRAINS["openset-local"]))

    def test_agent_chains_unchanged(self):
        for agent in ("evolve", "yomkino", "security"):
            self.assertEqual(ai_router.CHAINS[f"aether-{agent}"][0], "colibri-local")


if __name__ == "__main__":
    unittest.main()
