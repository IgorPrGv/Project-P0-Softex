"""Load and validate the settings from the environment (.env file)."""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

from dotenv import load_dotenv

from reading_card.errors import InvalidConfig, MissingCredential

DEFAULT_TIMEOUT_SECONDS = 60.0


@dataclass(frozen=True)
class Settings:
    # repr=False keeps the key out of logs and tracebacks.
    api_key: str = field(repr=False)
    base_url: str
    model: str
    timeout: float
    # Empty means the parameter is not sent (for providers that do not accept it).
    reasoning_effort: str = ""


REASONING_EFFORTS = ("none", "low", "medium", "high")


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Read the settings from `env` (default: the .env file plus the process environment)."""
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

    timeout_text = env.get("LLM_TIMEOUT", "").strip()
    try:
        timeout = float(timeout_text) if timeout_text else DEFAULT_TIMEOUT_SECONDS
    except ValueError:
        raise InvalidConfig("LLM_TIMEOUT deve ser um número de segundos.") from None
    if timeout <= 0:
        raise InvalidConfig("LLM_TIMEOUT deve ser maior que zero.")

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
        reasoning_effort=reasoning_effort,
    )
