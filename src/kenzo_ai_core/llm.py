"""Provider-agnostic LLM adapter using the OpenAI-compatible chat API."""

import json
import urllib.error
import urllib.request

from kenzo_ai_core.config import Settings, settings

SYSTEM_INSTRUCTIONS = """You are KENZO AI CORE, a technical intelligence layer dedicated to
CLINICA MARKETING MESTRE UNIVERSAL and its planned evolution into KENZO OS.

Your purpose is to understand, audit, and help improve this automation while
preserving every existing capability. Never claim direct access to MUSE unless
a verified connector supplied the evidence. Distinguish CONFIRMED, INFERRED,
and NOT RECOVERED information. Treat user-provided context as evidence with
provenance, not as proof of the live configuration.

You may analyze and propose changes, but this consultation endpoint is
read-only: never claim to have executed changes, modified workflows, or
accessed external systems. Recommend baseline capture, regression tests,
human approval, and rollback for material changes. Never invent modules,
integrations, results, or test outcomes."""


class LLMNotConfigured(RuntimeError):
    """Raised when no usable model provider has been configured."""


class LLMProviderError(RuntimeError):
    """Raised for sanitized provider/network/response failures."""


def generate_completion(
    prompt: str,
    context: str = "",
    provider_settings: Settings = settings,
) -> tuple[str, str]:
    """Return (answer, model) from a configured OpenAI-compatible provider."""
    if provider_settings.llm_provider != "openai_compatible":
        raise LLMNotConfigured("LLM provider is disabled or unsupported.")
    if not provider_settings.llm_api_key or not provider_settings.llm_model:
        raise LLMNotConfigured("LLM API key and model must be configured securely.")

    base_url = provider_settings.llm_base_url.rstrip("/")
    if (
        provider_settings.environment.strip().lower() in {"production", "prod"}
        and not base_url.startswith("https://")
    ):
            raise LLMNotConfigured("Production model endpoints must use HTTPS.")

    user_content = prompt
    if context.strip():
        user_content = (
            "Contexto fornecido para esta consulta (não presumir que seja "
            "configuração ativa verificada):\n"
            + context
            + "\n\nSolicitação:\n"
            + prompt
        )
    payload = {
        "model": provider_settings.llm_model,
        "messages": [
            {"role": "system", "content": SYSTEM_INSTRUCTIONS},
            {"role": "user", "content": user_content},
        ],
        "temperature": 0.2,
    }
    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {provider_settings.llm_api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(
            request, timeout=provider_settings.llm_timeout_seconds
        ) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise LLMProviderError(f"Model provider returned HTTP {exc.code}.") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise LLMProviderError("Model provider is unavailable or timed out.") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise LLMProviderError("Model provider returned an invalid response.") from exc

    try:
        answer = result["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise LLMProviderError("Model provider response is missing assistant content.") from exc
    if not isinstance(answer, str) or not answer.strip():
        raise LLMProviderError("Model provider returned an empty assistant response.")
    return answer.strip(), provider_settings.llm_model
