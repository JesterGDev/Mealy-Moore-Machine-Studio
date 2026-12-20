"""FSM core: validation, simulation, minimization, conversion, composition.

Public interface (all take machine dictionaries in the shared JSON format):
``validate_machine``, ``simulate_machine``, ``minimize_machine``,
``convert_machine``, ``compose_machines``, ``get_test_helpers``, ``FSMError``.
"""

from .composition import compose_machines
from .conversion import convert_machine
from .errors import FSMError
from .minimization import minimize_machine
from .simulation import simulate_machine
from .conformance_helpers import get_test_helpers
from .validation import validate_machine

__all__ = [
    "FSMError",
    "compose_machines",
    "convert_machine",
    "get_test_helpers",
    "minimize_machine",
    "simulate_machine",
    "validate_machine",
]
