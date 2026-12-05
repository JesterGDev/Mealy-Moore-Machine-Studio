"""FSM core package (owned by Minahil Saeed).

Provides public functions for validation, simulation, minimization,
Mealy/Moore conversion, and synchronous composition.
"""

from app.fsm_core.operations import (
    compose_machines,
    convert_machine,
    minimize_machine,
    simulate_machine,
    validate_machine,
)

__all__ = [
    "compose_machines",
    "convert_machine",
    "minimize_machine",
    "simulate_machine",
    "validate_machine",
]
