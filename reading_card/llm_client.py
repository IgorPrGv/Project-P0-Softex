"""Call the OpenAI-compatible endpoint and turn SDK errors into domain errors."""

import logging
import time
from dataclasses import dataclass

import openai
from openai import OpenAI

from reading_card.config import Settings
from reading_card.errors import (
    CommunicationFailure,
    InvalidConfig,
    InvalidCredential,
    LLMUnavailable,
    RequestTimeout,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ModelReply:
    content: str | None
    finish_reason: str | None


def create_client(settings: Settings) -> OpenAI:
    # max_retries=0: failures surface at once, with a clear message, instead of silent retries.
    return OpenAI(
        api_key=settings.api_key,
        base_url=settings.base_url,
        timeout=settings.timeout,
        max_retries=0,
    )


def request_completion(settings: Settings, messages: list[dict], client=None) -> ModelReply:
    """Send the messages and return the raw reply. `client` can be replaced in tests."""
    client = client or create_client(settings)
    options = {}
    if settings.reasoning_effort:
        options["reasoning_effort"] = settings.reasoning_effort
    logger.info(
        "calling model=%s temperature=%s max_tokens=%s reasoning_effort=%s timeout=%ss",
        settings.model, settings.temperature, settings.max_tokens,
        settings.reasoning_effort or "-", settings.timeout,
    )
    started = time.perf_counter()
    try:
        response = client.chat.completions.create(
            model=settings.model,
            messages=messages,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
            response_format={"type": "json_object"},
            **options,
        )
    except openai.OpenAIError as error:
        # Only the error class and HTTP status are logged, never the response body.
        logger.warning(
            "model call failed after %.1fs: %s status=%s",
            time.perf_counter() - started, type(error).__name__,
            getattr(error, "status_code", "-"),
        )
        raise _to_domain_error(error, settings) from None

    elapsed = time.perf_counter() - started
    if not response.choices:
        logger.info("model replied in %.1fs with no choices", elapsed)
        return ModelReply(content=None, finish_reason=None)
    choice = response.choices[0]
    usage = getattr(response, "usage", None)
    logger.info(
        "model replied in %.1fs finish_reason=%s prompt_tokens=%s completion_tokens=%s total_tokens=%s",
        elapsed, choice.finish_reason,
        getattr(usage, "prompt_tokens", "-"), getattr(usage, "completion_tokens", "-"),
        getattr(usage, "total_tokens", "-"),
    )
    return ModelReply(content=choice.message.content, finish_reason=choice.finish_reason)


def _to_domain_error(error: openai.OpenAIError, settings: Settings) -> Exception:
    """Translate an SDK error into a domain error with a message for the user."""
    # APITimeoutError is a subclass of APIConnectionError, so it must come first.
    if isinstance(error, openai.APITimeoutError):
        return RequestTimeout(
            f"O modelo não respondeu em {settings.timeout:g} segundos. Tente de novo "
            "ou aumente LLM_TIMEOUT no .env."
        )
    if isinstance(error, openai.APIConnectionError):
        return CommunicationFailure(
            "Não foi possível conectar ao provedor do LLM. Confira a internet e LLM_BASE_URL."
        )
    if isinstance(error, (openai.AuthenticationError, openai.PermissionDeniedError)):
        return InvalidCredential("A chave foi recusada pelo provedor. Confira LLM_API_KEY no .env.")
    if isinstance(error, openai.BadRequestError):
        # Gemini answers 400 (not 401) when the API key is invalid (verified 2026-12-05).
        return InvalidCredential(
            "O provedor recusou a requisição (400). No Gemini isso indica chave inválida: "
            "confira LLM_API_KEY no .env."
        )
    if isinstance(error, openai.NotFoundError):
        return InvalidConfig(
            f"Modelo '{settings.model}' não encontrado ou indisponível para a sua chave. "
            "Confira LLM_MODEL no .env."
        )
    if isinstance(error, openai.RateLimitError):
        return LLMUnavailable("Limite de uso do provedor atingido. Espere um pouco e tente de novo.")
    if isinstance(error, openai.APIStatusError):
        return LLMUnavailable(
            f"O provedor do LLM está indisponível no momento (erro {error.status_code}). "
            "Tente de novo mais tarde."
        )
    return LLMUnavailable("Falha inesperada ao chamar o provedor do LLM. Tente de novo.")
