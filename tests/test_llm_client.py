"""Model call with a fake client: request parameters and simulated SDK errors."""

import openai
import pytest

from reading_card import errors
from reading_card.config import Settings
from reading_card.llm_client import request_completion
from tests.conftest import (
    FakeClient,
    connection_error,
    fake_reply,
    status_error,
    timeout_error,
)

MESSAGES = [{"role": "user", "content": "resumo"}]


def test_sends_parameters_from_settings(settings):
    client = fake_reply()
    request_completion(settings, MESSAGES, client=client)
    sent = client.last_request
    assert sent["model"] == "test-model"
    assert sent["temperature"] == 0.0
    assert sent["max_tokens"] == 500
    assert sent["reasoning_effort"] == "low"
    assert sent["response_format"] == {"type": "json_object"}
    assert sent["messages"] == MESSAGES


def test_reasoning_effort_is_not_sent_when_empty():
    settings = Settings(api_key="k", base_url="https://example.test", model="m")
    client = fake_reply()
    request_completion(settings, MESSAGES, client=client)
    assert "reasoning_effort" not in client.last_request


def test_returns_content_and_finish_reason(settings):
    result = request_completion(settings, MESSAGES, client=fake_reply(finish_reason="length"))
    assert result.finish_reason == "length"
    assert '"tipo_estudo"' in result.content


def test_reply_without_choices(settings):
    result = request_completion(settings, MESSAGES, client=FakeClient(choices=False))
    assert result.content is None


@pytest.mark.parametrize(
    "sdk_error, domain_error, exit_code",
    [
        (timeout_error(), errors.RequestTimeout, 3),
        (connection_error(), errors.CommunicationFailure, 3),
        (status_error(openai.AuthenticationError, 401), errors.InvalidCredential, 3),
        (status_error(openai.PermissionDeniedError, 403), errors.InvalidCredential, 3),
        (status_error(openai.BadRequestError, 400), errors.InvalidCredential, 3),
        (status_error(openai.NotFoundError, 404), errors.InvalidConfig, 2),
        (status_error(openai.RateLimitError, 429), errors.LLMUnavailable, 3),
        (status_error(openai.InternalServerError, 503), errors.LLMUnavailable, 3),
    ],
    ids=["timeout", "connection", "401", "403", "400", "404", "429", "503"],
)
def test_sdk_errors_become_domain_errors(settings, sdk_error, domain_error, exit_code):
    with pytest.raises(domain_error) as raised:
        request_completion(settings, MESSAGES, client=FakeClient(error=sdk_error))
    assert raised.value.exit_code == exit_code
    assert "sk-" not in raised.value.message
