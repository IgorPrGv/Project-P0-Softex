"""Terminal entry point: read the abstract, run the flow and print the result."""

import sys

from reading_card.config import load_settings
from reading_card.errors import InvalidInput, ReadingCardError
from reading_card.llm_client import request_completion
from reading_card.models import FIELD_LABELS, ReadingCard
from reading_card.parser import parse_reply
from reading_card.prompt import build_messages

MIN_WORDS = 30
MAX_WORDS = 600


def read_abstract() -> str:
    """Read from stdin: until an empty line when typed, or the whole input when piped."""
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


def validate_abstract(abstract: str) -> str:
    """Reject empty, too short or too long input before spending a model call."""
    words = len(abstract.split())
    if words == 0:
        raise InvalidInput("Nenhum texto recebido. Cole o resumo do artigo.")
    if words < MIN_WORDS:
        raise InvalidInput(
            f"Texto curto demais ({words} palavras). Um resumo tem pelo menos {MIN_WORDS}."
        )
    if words > MAX_WORDS:
        raise InvalidInput(
            f"Texto longo demais ({words} palavras). Envie só o resumo, até {MAX_WORDS} palavras."
        )
    return abstract


def show_card(card: ReadingCard) -> None:
    print("\nFICHA DE LEITURA")
    for key, label in FIELD_LABELS.items():
        value = getattr(card, key)
        if key == "tipo_estudo":
            value = value.value
        print(f"{label:<15}: {value}")


def run() -> None:
    settings = load_settings()
    abstract = validate_abstract(read_abstract())
    reply = request_completion(settings, build_messages(abstract))
    show_card(parse_reply(reply))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        run()
    except ReadingCardError as error:
        print(f"Erro: {error.message}", file=sys.stderr)
        return error.exit_code
    except KeyboardInterrupt:
        print("\nCancelado.", file=sys.stderr)
        return 130
    return 0
