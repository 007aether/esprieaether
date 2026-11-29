"""D23 — le routeur EsprieAether décide avant FreeLLMAPI, sans clé ni outil."""
from atulya import server
from atulya.settings import Settings
from tools.plugins.brain import Message, OpenAICompatibleProvider


def _settings():
    return Settings(
        assistant_name="Atulya", host="127.0.0.1", port=8501,
        data_dir="", models_dir="", model_provider="openai-compatible",
        model_name="openset-llm", model_base_url="http://127.0.0.1:8080/v1",
        model_api_key="",
    )


def _base_env(monkeypatch):
    monkeypatch.setenv("ATULYA_FREELLM_PRIMARY", "1")
    monkeypatch.setenv("ATULYA_FREELLM_BASE_URL", "http://127.0.0.1:31415/v1")
    monkeypatch.setenv("ATULYA_FREELLM_MODEL", "gemini-flash-lite")
    monkeypatch.setenv("FREELLMAPI_KEY", "cle-de-test")
    monkeypatch.delenv("ATULYA_FREELLM_KEY_FILE", raising=False)


def test_router_decides_before_freellm_with_local_fallback(monkeypatch):
    _base_env(monkeypatch)
    monkeypatch.setenv("ATULYA_AETHER_ROUTER", "1")
    brain = server._make_brain(_settings())
    assert brain is not None
    automatic = brain._provider
    assert automatic.__class__.__name__ == "AutomaticProvider"
    router, freellm = automatic._providers
    assert router._name == "Aether router"
    assert router._base_url == "http://127.0.0.1:11435/v1"
    assert router._model == "aether-auto"
    assert router._api_key == ""
    assert router._send_tools is False
    assert freellm._name == "FreeLLMAPI"
    assert freellm._base_url == "http://127.0.0.1:31415/v1"
    assert freellm._api_key == "cle-de-test"
    fallback = automatic._local_provider
    assert fallback._base_url == "http://127.0.0.1:31416/v1"
    assert fallback._model == "dolphin3"
    assert automatic._hedge_delay > 0
    assert automatic._attempt_timeout >= 6


def test_router_flag_off_keeps_freellm_first(monkeypatch):
    _base_env(monkeypatch)
    monkeypatch.delenv("ATULYA_AETHER_ROUTER", raising=False)
    brain = server._make_brain(_settings())
    assert brain._provider._providers[0]._name == "FreeLLMAPI"
    assert len(brain._provider._providers) == 1


def test_router_model_override_stays_local_and_tool_free(monkeypatch):
    _base_env(monkeypatch)
    monkeypatch.setenv("ATULYA_AETHER_ROUTER", "1")
    monkeypatch.setenv("ATULYA_AETHER_ROUTER_MODEL", "aether-evolve")
    monkeypatch.setenv("ATULYA_AETHER_ROUTER_BASE_URL", "http://127.0.0.1:11435/v1")
    brain = server._make_brain(_settings())
    router = brain._provider._providers[0]
    assert router._model == "aether-evolve"
    assert router._base_url.startswith("http://127.0.0.1:")
    payload = router._payload([Message(role="user", content=" salam")], stream=False,
                              tools=[{"type": "function", "function": {"name": "x"}}])
    assert payload["model"] == "aether-evolve"
    assert "tools" not in payload
    assert "Authorization" not in router._headers()


def test_no_router_secret_is_read_from_disk(monkeypatch):
    _base_env(monkeypatch)
    monkeypatch.setenv("ATULYA_AETHER_ROUTER", "1")
    monkeypatch.setenv("ATULYA_AETHER_ROUTER_MODEL", "auto")
    provider = OpenAICompatibleProvider(
        name="Aether router", model="auto", base_url="http://127.0.0.1:11435/v1",
        api_key="", send_tools=False,
    )
    assert provider._headers() == {"Accept": "application/json"}
