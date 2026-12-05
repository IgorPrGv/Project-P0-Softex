"""Handling simulated model replies."""

import json

import pytest

from reading_card.errors import EmptyResponse, UnexpectedResponse
from reading_card.llm_client import ModelReply
from reading_card.models import StudyType
from reading_card.parser import parse_reply
from tests.conftest import VALID_CARD


def reply(data, finish_reason="stop"):
    content = data if isinstance(data, str) or data is None else json.dumps(data, ensure_ascii=False)
    return ModelReply(content=content, finish_reason=finish_reason)


def test_valid_reply_becomes_a_reading_card():
    card = parse_reply(reply(VALID_CARD))
    assert card.tipo_estudo is StudyType.EMPIRICAL
    assert card.limitacoes == "não informado"


def test_accepts_json_inside_a_code_fence():
    fenced = "```json\n" + json.dumps(VALID_CARD) + "\n```"
    assert parse_reply(reply(fenced)).dados == VALID_CARD["dados"]


@pytest.mark.parametrize("written", ["Empírico", " EMPIRICO ", "proposta de método"])
def test_study_type_tolerates_accents_case_and_spaces(written):
    card = parse_reply(reply({**VALID_CARD, "tipo_estudo": written}))
    assert card.tipo_estudo in (StudyType.EMPIRICAL, StudyType.METHOD_PROPOSAL)


@pytest.mark.parametrize("content", [None, "", "   "])
def test_empty_reply(content):
    with pytest.raises(EmptyResponse) as raised:
        parse_reply(reply(content))
    assert raised.value.exit_code == 4


def test_cut_reply_is_rejected_even_if_it_looks_valid():
    with pytest.raises(UnexpectedResponse, match="cortada"):
        parse_reply(reply(VALID_CARD, finish_reason="length"))


@pytest.mark.parametrize(
    "content, message",
    [
        ("{not json", "JSON válido"),
        ("[1, 2]", "não um objeto"),
        ({"tipo_estudo": "revisao"}, "Faltam campos"),
        ({**VALID_CARD, "tipo_estudo": "estudo de caso"}, "fora da lista"),
        ({**VALID_CARD, "problema": ""}, "'problema'"),
        ({**VALID_CARD, "resultados": 42}, "'resultados'"),
    ],
)
def test_unexpected_formats(content, message):
    with pytest.raises(UnexpectedResponse, match=message):
        parse_reply(reply(content))
