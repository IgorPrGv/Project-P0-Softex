"""Terminal entry point: read the abstract, run the flow and print the result."""

import logging
import sys

from dotenv import load_dotenv

from reading_card.config import load_settings
from reading_card.errors import InvalidInput, ReadingCardError
from reading_card.llm_client import request_completion
from reading_card.logging_setup import LOG_FILE, setup_logging
from reading_card.models import FIELD_LABELS, ReadingCard
from reading_card.parser import parse_reply
from reading_card.prompt import build_messages

logger = logging.getLogger(__name__)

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
            f"Texto curto demais ({words} {'palavra' if words == 1 else 'palavras'}). "
            f"Um resumo tem pelo menos {MIN_WORDS}."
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
    # Only the size is logged: the abstract itself stays out of the logs.
    logger.info("input accepted: %d characters, %d words", len(abstract), len(abstract.split()))
    reply = request_completion(settings, build_messages(abstract))
    card = parse_reply(reply)
    logger.info("reading card created: tipo_estudo=%s", card.tipo_estudo.value)
    show_card(card)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    load_dotenv()
    setup_logging()
    logger.info("run started")
    try:
        run()
    except ReadingCardError as error:
        logger.warning("run failed: %s exit_code=%d", type(error).__name__, error.exit_code)
        print(f"Erro: {error.message}", file=sys.stderr)
        return error.exit_code
    except KeyboardInterrupt:
        logger.info("run cancelled by the user")
        print("\nCancelado.", file=sys.stderr)
        return 130
    except Exception:
        # Unknown bug: full traceback goes to the log file, the user gets a short message.
        logger.exception("unexpected error")
        print(f"Erro inesperado. Detalhes técnicos em {LOG_FILE}.", file=sys.stderr)
        return 1
    logger.info("run finished")
    return 0
