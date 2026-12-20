"""Exceptions raised by the FSM core public functions."""


class FSMError(ValueError):
    """Raised when an operation cannot be performed.

    ``message`` is a single readable sentence suitable for showing to a user.
    ``errors`` lists every individual problem found (at least ``[message]``).
    """

    def __init__(self, message, errors=None):
        super().__init__(message)
        self.message = message
        self.errors = list(errors) if errors else [message]
