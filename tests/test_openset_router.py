"""D23/D26 — openset-llm en tête du routeur et des chaînes d'agents, sans secret."""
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

    def test_agent_chains_start_with_live_brain(self):
        # D26 : attente mise à jour avec la preuve réelle — colibri-local → 404,
        # openset-local → PONG sur :8080. Ce n'est pas un assouplissement :
        # on exige maintenant le cerveau vivant en première position.
        for agent in ("evolve", "yomkino", "security", "research", "quality", "general"):
            self.assertEqual(ai_router.CHAINS[f"aether-{agent}"][0], "openset-local")
            self.assertIn("colibri-local", ai_router.CHAINS[f"aether-{agent}"])

    def test_agent_models_route_through_live_brain(self):
        # Les agents du mesh appellent aether-<agent> : c'est AGENT_MODELS["chain"]
        # qui est utilisé (server.py:466), pas CHAINS. On vérifie donc le vrai chemin.
        for name in ("aether-security", "aether-research", "aether-evolve",
                     "aether-quality", "aether-general", "aether-yomkino"):
            chain = ai_router.AGENT_MODELS[name]["chain"]
            self.assertEqual(chain[0], "openset-local", name)
            self.assertEqual(chain[-1], "openai", name)
        # Les agents qui ne commençaient pas par colibri ne sont pas déplacés.
        self.assertEqual(ai_router.AGENT_MODELS["aether-market"]["chain"][0], "groq")
        self.assertEqual(ai_router.AGENT_MODELS["aether-redteam"]["chain"][0], "groq")


if __name__ == "__main__":
    unittest.main()
