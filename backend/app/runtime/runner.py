"""Placeholder runtime helpers for executing generated C and Python FSM programs.

Owner: Dawar Shaheer
See docs/c-runtime-protocol.md for the DRAFT execution and reset protocol.
"""

from typing import Any


def run_c_program(
    c_source: str,
    machine: dict[str, Any],
    tests: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compile generated C source with a desktop test wrapper and execute test cases."""
    raise NotImplementedError("run_c_program is not implemented yet (owner: Dawar).")


def run_python_program(
    python_source: str,
    machine: dict[str, Any],
    tests: list[dict[str, Any]],
) -> dict[str, Any]:
    """Execute generated Python FSM code against the provided test cases."""
    raise NotImplementedError("run_python_program is not implemented yet (owner: Dawar).")


def compare_outputs(expected: dict[str, Any], actual: dict[str, Any]) -> bool:
    """Compare expected vs. actual test output traces using the shared output convention."""
    raise NotImplementedError("compare_outputs is not implemented yet (owner: Dawar).")
