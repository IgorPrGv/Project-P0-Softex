"""Call the OpenAI-compatible endpoint and turn SDK errors into domain errors."""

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

# Fixed in this level; becomes configurable in the advanced level.
TEMPERATURE = 0
# Reasoning models count hidden "thinking" tokens in this limit, so it needs headroom:
# with 800, gemini-3.5-flash cut the answer in 4 of 5 examples (2026-12-05).
MAX_TOKENS = 2000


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
    try:
        response = client.chat.completions.create(
            model=settings.model,
            messages=messages,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
            response_format={"type": "json_object"},
            **options,
        )
    # APITimeoutError is a subclass of APIConnectionError, so it must come first.
    except openai.APITimeoutError:
        raise RequestTimeout(
            f"O modelo não respondeu em {settings.timeout:g} segundos. Tente de novo "
            "ou aumente LLM_TIMEOUT no .env."
        ) from None
    except openai.APIConnectionError:
        raise CommunicationFailure(
            "Não foi possível conectar ao provedor do LLM. Confira a internet e LLM_BASE_URL."
        ) from None
    except (openai.AuthenticationError, openai.PermissionDeniedError):
        raise InvalidCredential(
            "A chave foi recusada pelo provedor. Confira LLM_API_KEY no .env."
        ) from None
    except openai.BadRequestError:
        # Gemini answers 400 (not 401) when the API key is invalid (verified 2026-12-05).
        raise InvalidCredential(
            "O provedor recusou a requisição (400). No Gemini isso indica chave inválida: "
            "confira LLM_API_KEY no .env."
        ) from None
    except openai.NotFoundError:
        raise InvalidConfig(
            f"Modelo '{settings.model}' não encontrado ou indisponível para a sua chave. "
            "Confira LLM_MODEL no .env."
        ) from None
    except openai.RateLimitError:
        raise LLMUnavailable(
            "Limite de uso do provedor atingido. Espere um pouco e tente de novo."
        ) from None
    except openai.APIStatusError as error:
        raise LLMUnavailable(
            f"O provedor do LLM está indisponível no momento (erro {error.status_code}). "
            "Tente de novo mais tarde."
        ) from None

    if not response.choices:
        return ModelReply(content=None, finish_reason=None)
    choice = response.choices[0]
    return ModelReply(content=choice.message.content, finish_reason=choice.finish_reason)
