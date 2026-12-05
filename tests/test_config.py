"""Loading the configuration, including missing credential."""

import pytest

from reading_card.config import DEFAULT_MAX_TOKENS, DEFAULT_TIMEOUT_SECONDS, load_settings
from reading_card.errors import InvalidConfig, MissingCredential
from tests.conftest import SECRET_KEY

BASE_ENV = {
    "LLM_API_KEY": SECRET_KEY,
    "LLM_BASE_URL": "https://example.test/v1",
    "LLM_MODEL": "test-model",
}


def env(**changes):
    return {**BASE_ENV, **changes}


def test_loads_required_values_and_defaults():
    settings = load_settings(BASE_ENV)
    assert settings.model == "test-model"
    assert settings.timeout == DEFAULT_TIMEOUT_SECONDS
    assert settings.temperature == 0
    assert settings.max_tokens == DEFAULT_MAX_TOKENS
    assert settings.reasoning_effort == ""


def test_reads_optional_model_parameters():
    settings = load_settings(
        env(LLM_TIMEOUT="30", LLM_TEMPERATURE="0.7", LLM_MAX_TOKENS="1200", LLM_REASONING_EFFORT="LOW")
    )
    assert (settings.timeout, settings.temperature, settings.max_tokens) == (30, 0.7, 1200)
    assert settings.reasoning_effort == "low"


@pytest.mark.parametrize("value", [None, "", "   "])
def test_missing_credential(value):
    data = dict(BASE_ENV)
    if value is None:
        del data["LLM_API_KEY"]
    else:
        data["LLM_API_KEY"] = value
    with pytest.raises(MissingCredential) as raised:
        load_settings(data)
    assert raised.value.exit_code == 2


@pytest.mark.parametrize(
    "changes, message",
    [
        ({"LLM_BASE_URL": ""}, "LLM_BASE_URL"),
        ({"LLM_BASE_URL": "example.test/v1"}, "LLM_BASE_URL"),
        ({"LLM_MODEL": ""}, "LLM_MODEL"),
        ({"LLM_TIMEOUT": "abc"}, "LLM_TIMEOUT"),
        ({"LLM_TIMEOUT": "0"}, "LLM_TIMEOUT"),
        ({"LLM_TEMPERATURE": "3"}, "LLM_TEMPERATURE"),
        ({"LLM_MAX_TOKENS": "1.5"}, "LLM_MAX_TOKENS"),
        ({"LLM_MAX_TOKENS": "-1"}, "LLM_MAX_TOKENS"),
        ({"LLM_REASONING_EFFORT": "maximum"}, "LLM_REASONING_EFFORT"),
    ],
)
def test_invalid_values_name_the_variable(changes, message):
    with pytest.raises(InvalidConfig, match=message):
        load_settings(env(**changes))


def test_key_does_not_appear_in_settings_repr():
    assert SECRET_KEY not in repr(load_settings(BASE_ENV))
