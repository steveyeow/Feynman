"""Offline checks for the optional Infron chat provider."""

import json

import httpx
import pytest

from app.core import config, providers


def test_infron_chat_request_and_usage(monkeypatch):
    monkeypatch.setattr(config, "INFRON_API_KEY", "test-key")
    monkeypatch.setattr(config, "INFRON_BASE_URL", "https://gateway.example/v1/")
    monkeypatch.setattr(config, "INFRON_CHAT_MODEL", "openai/gpt-4o-mini")
    monkeypatch.setattr(config, "PROVIDER_ORDER", ["infron"])
    monkeypatch.setattr(config, "CHAT_PROVIDER", "auto")

    def respond(request):
        assert str(request.url) == "https://gateway.example/v1/chat/completions"
        assert request.headers["Authorization"] == "Bearer test-key"
        payload = json.loads(request.content)
        assert payload["model"] == "openai/gpt-4o-mini"
        assert payload["messages"] == [
            {"role": "system", "content": "Explain briefly."},
            {"role": "user", "content": "What is a photon?"},
        ]
        return httpx.Response(200, json={
            "choices": [{"message": {"content": "A quantum of light."}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        })

    client = httpx.Client
    transport = httpx.MockTransport(respond)
    monkeypatch.setattr(httpx, "Client", lambda **kw: client(transport=transport, **kw))
    assert providers.pick_provider("chat").name == "infron"
    result, provider = providers.chat_with_fallback("Explain briefly.", "What is a photon?")
    assert provider.name == "infron"
    assert result.content == "A quantum of light."
    assert result.usage == providers.TokenUsage(10, 5, 15)


def test_infron_skips_embeddings_and_does_not_reuse_openai_key(monkeypatch):
    monkeypatch.setattr(config, "PROVIDER_ORDER", ["infron", "openai"])
    monkeypatch.setattr(config, "CHAT_PROVIDER", "infron")
    monkeypatch.setattr(config, "EMBED_PROVIDER", "auto")
    monkeypatch.setattr(config, "OPENAI_API_KEY", "other-key")
    monkeypatch.setattr(config, "OPENAI_EMBED_MODEL", "text-embedding-3-small")
    monkeypatch.setattr(config, "INFRON_API_KEY", "")
    with pytest.raises(providers.ProviderError, match="infron key missing"):
        providers.pick_provider("chat")

    monkeypatch.setattr(config, "INFRON_API_KEY", "test-key")
    assert providers.pick_provider("chat").name == "infron"
    assert providers.pick_provider("embed").name == "openai"
    monkeypatch.setattr(config, "EMBED_PROVIDER", "infron")
    with pytest.raises(providers.ProviderError, match="does not support embeddings"):
        providers.pick_provider("embed")
