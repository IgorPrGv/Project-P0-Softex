"""Shared test helpers. No test makes a real call to the LLM."""

import json
from types import SimpleNamespace

import httpx2  # HTTP library used by the openai SDK; needed to build its exceptions
import openai
import pytest

from reading_card.config import Settings

VALID_CARD = {
    "tipo_estudo": "empirico",
    "problema": "Prever ganho de peso após transplante renal.",
    "metodo": "Regressão Elastic Net com validação cruzada.",
    "dados": "374 receptores adultos.",
    "resultados": "R² = 0,10.",
    "limitacoes": "não informado",
}

# Long enough to pass the input validation (30 to 600 words).
SAMPLE_ABSTRACT = (
    "This retrospective cohort study evaluated whether machine learning can predict weight "
    "gain after kidney transplantation using routine clinical and demographic variables "
    "collected before surgery in a single transplant center over five years."
)

SECRET_KEY = "sk-test-secret-value-123"


@pytest.fixture
def settings() -> Settings:
    return Settings(
        api_key=SECRET_KEY,
        base_url="https://example.test/v1",
        model="test-model",
        timeout=5,
        temperature=0.0,
        max_tokens=500,
        reasoning_effort="low",
    )


class FakeClient:
    """Stands in for openai.OpenAI: records the request and returns or raises what it was given."""

    def __init__(self, content=None, finish_reason="stop", error=None, choices=True):
        self.content = content
        self.finish_reason = finish_reason
        self.error = error
        self.choices = choices
        self.last_request = None
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.last_request = kwargs
        if self.error is not None:
            raise self.error
        if not self.choices:
            return SimpleNamespace(choices=[], usage=None)
        message = SimpleNamespace(content=self.content)
        choice = SimpleNamespace(message=message, finish_reason=self.finish_reason)
        usage = SimpleNamespace(prompt_tokens=100, completion_tokens=50, total_tokens=150)
        return SimpleNamespace(choices=[choice], usage=usage)


def fake_reply(card: dict | None = None, **kwargs) -> FakeClient:
    return FakeClient(content=json.dumps(card or VALID_CARD, ensure_ascii=False), **kwargs)


_REQUEST = httpx2.Request("POST", "https://example.test/v1/chat/completions")


def status_error(cls, status_code: int):
    """Build an SDK error the same way the SDK does for an HTTP error response."""
    response = httpx2.Response(status_code, request=_REQUEST)
    return cls("error from provider", response=response, body=None)


def connection_error():
    return openai.APIConnectionError(request=_REQUEST)


def timeout_error():
    return openai.APITimeoutError(request=_REQUEST)
