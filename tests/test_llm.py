"""Tests for the provider-agnostic LLM adapter and consultation endpoint."""

import json
from typing import Any

import pytest
from fastapi.testclient import TestClient

import kenzo_ai_core.main as main_module
import kenzo_ai_core.llm as llm_module
from kenzo_ai_core.config import Settings
from kenzo_ai_core.llm import (
    LLMNotConfigured,
    generate_completion,
)
from kenzo_ai_core.main import app


class FakeResponse:
    def __init__(self, payload: dict[str, Any]) -> None:
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self) -> bytes:
        return self.payload


def configured_settings(**overrides: Any) -> Settings:
    values = {
        "llm_provider": "openai_compatible",
        "llm_base_url": "https://provider.example/v1",
        "llm_model": "test-model",
        "llm_api_key": "test-secret",
        "environment": "development",
    }
    values.update(overrides)
    return Settings(**values)


def test_llm_adapter_sends_scoped_prompt_and_returns_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, Any] = {}

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["authorization"] = request.get_header("Authorization")
        captured["timeout"] = timeout
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        return FakeResponse(
            {"choices": [{"message": {"content": "Análise concluída."}}]}
        )

    monkeypatch.setattr(llm_module.urllib.request, "urlopen", fake_urlopen)
    answer, model = generate_completion(
        "Identifique riscos.", "Contexto provisório da automação.",
        configured_settings(),
    )

    assert answer == "Análise concluída."
    assert model == "test-model"
    assert captured["url"] == "https://provider.example/v1/chat/completions"
    assert captured["authorization"] == "Bearer test-secret"
    assert captured["timeout"] == 45
    assert "Contexto provisório" in captured["payload"]["messages"][1]["content"]
    assert "preserving every existing capability" in captured["payload"]["messages"][0]["content"]


def test_llm_adapter_is_disabled_without_provider() -> None:
    with pytest.raises(LLMNotConfigured):
        generate_completion("Teste", provider_settings=Settings())


def test_production_rejects_non_https_model_endpoint() -> None:
    with pytest.raises(LLMNotConfigured):
        generate_completion(
            "Teste",
            provider_settings=configured_settings(
                environment="production",
                llm_base_url="http://provider.example/v1",
            ),
        )


def test_assistant_endpoint_reports_unconfigured_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(main_module.settings, "environment", "development")
    monkeypatch.setattr(main_module.settings, "api_bearer_token", "")
    monkeypatch.setattr(main_module.settings, "llm_provider", "disabled")
    response = TestClient(app).post(
        "/api/v1/assistant/consult",
        json={"prompt": "Como melhorar a auditoria?"},
    )
    assert response.status_code == 503


def test_assistant_endpoint_returns_model_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(main_module.settings, "environment", "development")
    monkeypatch.setattr(main_module.settings, "api_bearer_token", "")
    monkeypatch.setattr(main_module.settings, "llm_provider", "openai_compatible")
    monkeypatch.setattr(
        main_module,
        "generate_completion",
        lambda prompt, context: ("Resposta de teste.", "test-model"),
    )
    response = TestClient(app).post(
        "/api/v1/assistant/consult",
        json={"prompt": "Audite a estrutura.", "context": "Somente dados fornecidos."},
    )
    assert response.status_code == 200
    assert response.json() == {
        "provider": "openai_compatible",
        "model": "test-model",
        "answer": "Resposta de teste.",
    }
