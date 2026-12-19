"""Build the messages sent to the model."""

from reading_card.models import StudyType

# Study types and their definitions.
STUDY_TYPE_DEFINITIONS = {
    StudyType.METHOD_PROPOSAL: "os autores apresentam um método, modelo, algoritmo, sistema ou "
    "plataforma próprios, mesmo que também façam experimentos para avaliá-los",
    StudyType.EMPIRICAL: "os autores coletam ou analisam dados para responder a uma pergunta, "
    "sem apresentar um método próprio como contribuição principal",
    StudyType.REVIEW: "os autores reúnem e discutem trabalhos já publicados",
    StudyType.THEORETICAL: "os autores desenvolvem conceitos, argumentos ou demonstrações, sem dados",
    StudyType.OTHER: "nenhum dos anteriores",
}

_STUDY_TYPES = "\n".join(
    f'    "{study_type.value}": {definition}'
    for study_type, definition in STUDY_TYPE_DEFINITIONS.items()
)

SYSTEM_PROMPT = f"""Você ajuda estudantes a fazer revisão de literatura.
Recebe o resumo (abstract) de um artigo científico, em português ou inglês,
e devolve uma ficha de leitura em português.

Regras:
- Use apenas o que está escrito no resumo. Se um campo não aparecer, escreva "não informado".
- Seja curto: no máximo 2 frases por campo.
- Responda somente com um objeto JSON, sem texto antes ou depois, com estas chaves:
  "tipo_estudo": um destes valores, escolhido pela contribuição principal do trabalho:
{_STUDY_TYPES}
  "problema": o que o trabalho tenta resolver
  "metodo": como o trabalho resolve
  "dados": base, amostra ou contexto usado
  "resultados": principais achados, com números se houver
  "limitacoes": limitações citadas pelos autores"""


def build_messages(abstract: str) -> list[dict[str, str]]:
    """Return the messages with the instructions and the abstract."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Resumo do artigo:\n<<<\n{abstract}\n>>>"},
    ]
