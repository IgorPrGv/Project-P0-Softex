"""Domain errors: each one carries a short message for the user and an exit code.

Exit codes:
    1  invalid input
    2  invalid or missing configuration
    3  failure talking to the LLM provider
    4  response from the model could not be used
"""


class ReadingCardError(Exception):
    """Base class for every error the application reports to the user."""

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
