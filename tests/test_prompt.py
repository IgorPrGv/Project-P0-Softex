"""Prompt tests."""

from reading_card.models import FIELD_LABELS, StudyType
from reading_card.prompt import STUDY_TYPE_DEFINITIONS, SYSTEM_PROMPT, build_messages
from tests.conftest import SAMPLE_ABSTRACT


def test_builds_system_and_user_messages():
    messages = build_messages(SAMPLE_ABSTRACT)
    assert [m["role"] for m in messages] == ["system", "user"]
    assert messages[0]["content"] == SYSTEM_PROMPT


def test_abstract_goes_between_delimiters():
    user_text = build_messages(SAMPLE_ABSTRACT)[1]["content"]
    assert f"<<<\n{SAMPLE_ABSTRACT}\n>>>" in user_text


def test_prompt_lists_every_field_and_study_type():
    for key in FIELD_LABELS:
        assert f'"{key}"' in SYSTEM_PROMPT
    for study_type in StudyType:
        assert f'"{study_type.value}": {STUDY_TYPE_DEFINITIONS[study_type]}' in SYSTEM_PROMPT
