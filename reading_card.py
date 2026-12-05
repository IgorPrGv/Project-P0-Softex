"""Turn a scientific article abstract into a structured reading card using an LLM.

Reads the abstract from the terminal, sends it to an OpenAI-compatible chat
endpoint (Gemini by default) and prints the reading card in Portuguese.
"""

import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

SYSTEM_PROMPT = """Você ajuda estudantes a fazer revisão de literatura.
Recebe o resumo (abstract) de um artigo científico, em português ou inglês,
e devolve uma ficha de leitura em português.

Regras:
- Use apenas o que está escrito no resumo. Se um campo não aparecer, escreva "não informado".
- Seja curto: no máximo 2 frases por campo.
- Responda somente com um objeto JSON, sem texto antes ou depois, com estas chaves:
  "tipo_estudo": um destes valores: "empirico", "proposta_de_metodo", "revisao", "teorico", "outro"
  "problema": o que o trabalho tenta resolver
  "metodo": como o trabalho resolve
  "dados": base, amostra ou contexto usado
  "resultados": principais achados, com números se houver
  "limitacoes": limitações citadas pelos autores"""

FIELD_LABELS = {
    "tipo_estudo": "Tipo de estudo",
    "problema": "Problema",
    "metodo": "Método",
    "dados": "Dados",
    "resultados": "Resultados",
    "limitacoes": "Limitações",
}


def read_abstract() -> str:
    """Read the abstract from stdin: until an empty line when typed, or the whole input when piped."""
    if not sys.stdin.isatty():
        sys.stdin.reconfigure(encoding="utf-8")
        return sys.stdin.read().strip()

    print("Cole o resumo do artigo e pressione Enter numa linha vazia para enviar:")
    lines = []
    for line in sys.stdin:
        if not line.strip():
            break
        lines.append(line.rstrip("\n"))
    return "\n".join(lines).strip()


def request_card(abstract: str) -> dict:
    """Send the abstract to the model and return the parsed reading card."""
    client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"])
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Resumo do artigo:\n<<<\n{abstract}\n>>>"},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)


def show_card(card: dict) -> None:
    """Print the reading card in a fixed field order."""
    print("\nFICHA DE LEITURA")
    for key, label in FIELD_LABELS.items():
        print(f"{label:<15}: {card.get(key, 'não informado')}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv()
    abstract = read_abstract()
    card = request_card(abstract)
    show_card(card)


if __name__ == "__main__":
    main()
