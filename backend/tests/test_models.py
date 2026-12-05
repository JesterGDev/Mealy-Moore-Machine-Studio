"""Tests for shared DRAFT Pydantic models against sample FSM JSON fixtures."""

from typing import Any

import pytest
from pydantic import ValidationError

from app.models import FSMMachine


def test_parse_sample_mealy_machine(sample_mealy_machine: dict[str, Any]) -> None:
    machine = FSMMachine.model_validate(sample_mealy_machine)
    assert machine.type == "mealy"
    assert machine.initial_state == "S0"
    assert len(machine.states) == 2
    assert len(machine.transitions) == 4
    assert machine.transitions[0].from_state == "S0"
    assert machine.transitions[0].output == "ready"


def test_parse_sample_moore_machine(sample_moore_machine: dict[str, Any]) -> None:
    machine = FSMMachine.model_validate(sample_moore_machine)
    assert machine.type == "moore"
    assert machine.states[0].output == "idle"
    assert machine.transitions[0].output is None


def test_reject_unknown_machine_type(sample_mealy_machine: dict[str, Any]) -> None:
    bad_payload = {**sample_mealy_machine, "type": "turing"}
    with pytest.raises(ValidationError):
        FSMMachine.model_validate(bad_payload)
