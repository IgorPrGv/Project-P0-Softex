"""Application errors, each with a user message and an exit code."""


class ReadingCardError(Exception):
    """Base class for the application errors."""

    exit_code = 1

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidInput(ReadingCardError):
    exit_code = 1


class InvalidConfig(ReadingCardError):
    exit_code = 2


class MissingCredential(InvalidConfig):
    exit_code = 2


class InvalidCredential(ReadingCardError):
    exit_code = 3


class LLMUnavailable(ReadingCardError):
    exit_code = 3


class CommunicationFailure(ReadingCardError):
    exit_code = 3


class RequestTimeout(ReadingCardError):
    exit_code = 3


class EmptyResponse(ReadingCardError):
    exit_code = 4


class UnexpectedResponse(ReadingCardError):
    exit_code = 4
