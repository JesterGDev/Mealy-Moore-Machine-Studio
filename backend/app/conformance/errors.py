"""Exceptions raised by the conformance testing module."""


class ConformanceError(ValueError):
    """Raised when conformance test generation or execution cannot proceed.

    ``message`` is a single readable sentence suitable for displaying to a user.
    ``errors`` lists every individual problem found (at least ``[message]``).
    """

    def __init__(self, message: str, errors: list[str] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.errors = list(errors) if errors else [message]
