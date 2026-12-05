"""Whole run through main(), with the model replaced by a fake client.

Also checks that the log file does not keep the key, the abstract or the answer.
"""

import io

import openai
import pytest

from reading_card import cli, config, llm_client, logging_setup
from tests.conftest import SAMPLE_ABSTRACT, SECRET_KEY, VALID_CARD, fake_reply, status_error

ENV = {
    "LLM_API_KEY": SECRET_KEY,
    "LLM_BASE_URL": "https://example.test/v1",
    "LLM_MODEL": "test-model",
    "LOG_LEVEL": "DEBUG",
}


@pytest.fixture
def run_app(monkeypatch, tmp_path, capsys):
    """Run main() in a temporary folder with a fake model; return (exit code, out, err, log)."""

    def _run(abstract: str, client):
        monkeypatch.chdir(tmp_path)
        # load_dotenv would find the developer's real .env; the test sets its own variables.
        monkeypatch.setattr(cli, "load_dotenv", lambda: None)
        monkeypatch.setattr(config, "load_dotenv", lambda: None)
        for name in ("LLM_TIMEOUT", "LLM_TEMPERATURE", "LLM_MAX_TOKENS", "LLM_REASONING_EFFORT"):
            monkeypatch.delenv(name, raising=False)
        for name, value in ENV.items():
            monkeypatch.setenv(name, value)
        monkeypatch.setattr(logging_setup, "LOG_DIR", tmp_path / "logs")
        monkeypatch.setattr(logging_setup, "LOG_FILE", tmp_path / "logs" / "app.log")
        monkeypatch.setattr(llm_client, "create_client", lambda settings: client)
        monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(abstract.encode("utf-8"))))
        code = cli.main()
        out, err = capsys.readouterr()
        log = (tmp_path / "logs" / "app.log").read_text(encoding="utf-8")
        return code, out, err, log

    return _run


def test_success_prints_the_card(run_app):
    code, out, err, log = run_app(SAMPLE_ABSTRACT, fake_reply())
    assert code == 0
    assert "FICHA DE LEITURA" in out
    assert "Tipo de estudo : empirico" in out
    assert err == ""
    assert "finish_reason=stop" in log


def test_invalid_credential_shows_short_message(run_app):
    client = fake_reply(error=status_error(openai.AuthenticationError, 401))
    code, out, err, log = run_app(SAMPLE_ABSTRACT, client)
    assert code == 3
    assert err.startswith("Erro: A chave foi recusada")
    assert "Traceback" not in err
    assert "InvalidCredential" in log


def test_short_input_never_calls_the_model(run_app):
    client = fake_reply()
    code, _, err, _ = run_app("curto demais", client)
    assert code == 1
    assert "curto demais" in err
    assert client.last_request is None


def test_log_keeps_no_secret_abstract_or_answer(run_app):
    _, _, _, log = run_app(SAMPLE_ABSTRACT, fake_reply())
    assert SECRET_KEY not in log
    assert SAMPLE_ABSTRACT[:40] not in log
    assert VALID_CARD["problema"] not in log
    assert "input accepted" in log
