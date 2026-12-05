"""Build the messages sent to the model."""

from reading_card.models import StudyType

_STUDY_TYPES = ", ".join(f'"{t.value}"' for t in StudyType)

SYSTEM_PROMPT = f"""Você ajuda estudantes a fazer revisão de literatura.
Recebe o resumo (abstract) de um artigo científico, em português ou inglês,
e devolve uma ficha de leitura em português.

Regras:
- Use apenas o que está escrito no resumo. Se um campo não aparecer, escreva "não informado".
- Seja curto: no máximo 2 frases por campo.
- Responda somente com um objeto JSON, sem texto antes ou depois, com estas chaves:
  "tipo_estudo": um destes valores: {_STUDY_TYPES}
  "problema": o que o trabalho tenta resolver
  "metodo": como o trabalho resolve
  "dados": base, amostra ou contexto usado
  "resultados": principais achados, com números se houver
  "limitacoes": limitações citadas pelos autores"""


def build_messages(abstract: str) -> list[dict[str, str]]:
    """Return the chat messages; the abstract goes between delimiters so it is read as data."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Resumo do artigo:\n<<<\n{abstract}\n>>>"},
    ]
