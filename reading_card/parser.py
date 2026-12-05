"""Turn the model reply into a validated ReadingCard.

JSON mode guarantees the format, not the content, so every field is checked here.
"""

import json
import unicodedata

from reading_card.errors import EmptyResponse, UnexpectedResponse
from reading_card.llm_client import ModelReply
from reading_card.models import FIELD_LABELS, ReadingCard, StudyType


def parse_reply(reply: ModelReply) -> ReadingCard:
    if reply.finish_reason == "length":
        raise UnexpectedResponse(
            "A resposta do modelo foi cortada por limite de tamanho e veio incompleta."
        )

    text = (reply.content or "").strip()
    if not text:
        raise EmptyResponse("O modelo devolveu uma resposta vazia. Tente de novo.")

    try:
        data = json.loads(_strip_code_fence(text))
    except json.JSONDecodeError:
        raise UnexpectedResponse("O modelo não devolveu um JSON válido.") from None
    if not isinstance(data, dict):
        raise UnexpectedResponse("O modelo devolveu JSON, mas não um objeto com os campos da ficha.")

    missing = [key for key in FIELD_LABELS if key not in data]
    if missing:
        raise UnexpectedResponse(f"Faltam campos na resposta do modelo: {', '.join(missing)}.")

    values = {}
    for key in FIELD_LABELS:
        value = data[key]
        if not isinstance(value, str) or not value.strip():
            raise UnexpectedResponse(f"O campo '{key}' veio vazio ou não é texto.")
        values[key] = value.strip()

    values["tipo_estudo"] = _parse_study_type(values["tipo_estudo"])
    return ReadingCard(**values)


def _strip_code_fence(text: str) -> str:
    """Some models wrap JSON in ```json ... ``` even in JSON mode."""
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


def _parse_study_type(value: str) -> StudyType:
    # Accept "Empírico" or "proposta de método" as the same value.
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    normalized = normalized.strip().lower().replace(" ", "_")
    try:
        return StudyType(normalized)
    except ValueError:
        allowed = ", ".join(t.value for t in StudyType)
        raise UnexpectedResponse(
            f"Tipo de estudo '{value}' fora da lista permitida ({allowed})."
        ) from None
