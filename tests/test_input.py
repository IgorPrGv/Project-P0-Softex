"""Input validation: rejected before any model call."""

import pytest

from reading_card.cli import MAX_WORDS, MIN_WORDS, validate_abstract
from reading_card.errors import InvalidInput
from tests.conftest import SAMPLE_ABSTRACT


def test_accepts_a_normal_abstract():
    assert validate_abstract(SAMPLE_ABSTRACT) == SAMPLE_ABSTRACT


@pytest.mark.parametrize("text", ["", "   ", "\n\n"])
def test_rejects_empty_input(text):
    with pytest.raises(InvalidInput, match="Nenhum texto"):
        validate_abstract(text)


def test_rejects_too_short_input():
    with pytest.raises(InvalidInput, match="curto demais"):
        validate_abstract("palavra " * (MIN_WORDS - 1))


def test_rejects_too_long_input():
    with pytest.raises(InvalidInput, match="longo demais"):
        validate_abstract("palavra " * (MAX_WORDS + 1))


def test_limits_are_inclusive():
    validate_abstract("palavra " * MIN_WORDS)
    validate_abstract("palavra " * MAX_WORDS)


def test_input_error_exit_code_is_1():
    with pytest.raises(InvalidInput) as raised:
        validate_abstract("")
    assert raised.value.exit_code == 1
