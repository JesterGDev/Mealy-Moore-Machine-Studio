"""Placeholder tests for the fsm_core module (owned by Minahil Saeed)."""

from typing import Any

import pytest

from app.fsm_core import (
    compose_machines,
    convert_machine,
    minimize_machine,
    simulate_machine,
    validate_machine,
)


def test_fsm_core_placeholders_raise_not_implemented(
    sample_mealy_machine: dict[str, Any],
    sample_moore_machine: dict[str, Any],
) -> None:
    with pytest.raises(NotImplementedError):
        validate_machine(sample_mealy_machine)
    with pytest.raises(NotImplementedError):
        simulate_machine(sample_mealy_machine, ["coin"])
    with pytest.raises(NotImplementedError):
        minimize_machine(sample_mealy_machine)
    with pytest.raises(NotImplementedError):
        convert_machine(sample_mealy_machine, "moore")
    with pytest.raises(NotImplementedError):
        compose_machines(sample_mealy_machine, sample_moore_machine)
