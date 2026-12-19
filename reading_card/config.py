"""Load and validate the settings from the .env file."""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

from dotenv import load_dotenv

from reading_card.errors import InvalidConfig, MissingCredential

DEFAULT_TIMEOUT_SECONDS = 180.0
DEFAULT_TEMPERATURE = 0.0
# Includes the hidden reasoning tokens of the model.
DEFAULT_MAX_TOKENS = 2000
REASONING_EFFORTS = ("none", "low", "medium", "high")


@dataclass(frozen=True)
class Settings:
    # Keep the key out of logs and tracebacks.
    api_key: str = field(repr=False)
    base_url: str
    model: str
    timeout: float = DEFAULT_TIMEOUT_SECONDS
    temperature: float = DEFAULT_TEMPERATURE
    max_tokens: int = DEFAULT_MAX_TOKENS
    # If empty, the parameter is not sent.
    reasoning_effort: str = ""


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Read the settings from the environment."""
    if env is None:
        load_dotenv()
        env = os.environ

    api_key = env.get("LLM_API_KEY", "").strip()
    if not api_key:
        raise MissingCredential(
            "LLM_API_KEY não foi definida. Copie .env.example para .env e preencha a sua chave."
        )

    base_url = env.get("LLM_BASE_URL", "").strip()
    if not base_url.startswith(("http://", "https://")):
        raise InvalidConfig(
            "LLM_BASE_URL ausente ou inválida: deve começar com http:// ou https://."
        )

    model = env.get("LLM_MODEL", "").strip()
    if not model:
        raise InvalidConfig("LLM_MODEL não foi definido no .env.")

    timeout = _read_number(env, "LLM_TIMEOUT", DEFAULT_TIMEOUT_SECONDS, float)
    if timeout <= 0:
        raise InvalidConfig("LLM_TIMEOUT deve ser maior que zero.")

    temperature = _read_number(env, "LLM_TEMPERATURE", DEFAULT_TEMPERATURE, float)
    if not 0 <= temperature <= 2:
        raise InvalidConfig("LLM_TEMPERATURE deve estar entre 0 e 2.")

    max_tokens = _read_number(env, "LLM_MAX_TOKENS", DEFAULT_MAX_TOKENS, int)
    if max_tokens <= 0:
        raise InvalidConfig("LLM_MAX_TOKENS deve ser um inteiro maior que zero.")

    reasoning_effort = env.get("LLM_REASONING_EFFORT", "").strip().lower()
    if reasoning_effort and reasoning_effort not in REASONING_EFFORTS:
        raise InvalidConfig(
            f"LLM_REASONING_EFFORT deve ser vazio ou um destes: {', '.join(REASONING_EFFORTS)}."
        )

    return Settings(
        api_key=api_key,
        base_url=base_url,
        model=model,
        timeout=timeout,
        temperature=temperature,
        max_tokens=max_tokens,
        reasoning_effort=reasoning_effort,
    )


def _read_number(env: Mapping[str, str], name: str, default, kind):
    """Read an optional number or return the default."""
    text = env.get(name, "").strip()
    if not text:
        return default
    try:
        return kind(text)
    except ValueError:
        expected = "um número inteiro" if kind is int else "um número"
        raise InvalidConfig(f"{name} deve ser {expected} (recebido: '{text}').") from None
