import pytest

from .. import FSMError, simulate_machine
from .helpers import load_sample


def test_mealy_convention():
    result = simulate_machine(load_sample("vending_mealy.json"), ["coin", "select", "select"])
    assert result == {
        "states": ["S0", "S1", "S0", "S0"],
        "initial_output": None,
        "outputs": ["ready", "dispense", "wait"],
        "final_state": "S0",
    }


def test_moore_convention():
    result = simulate_machine(load_sample("simple_moore.json"), ["start", "stop"])
    assert result == {
        "states": ["S0", "S1", "S0"],
        "initial_output": "idle",
        "outputs": ["running", "idle"],
        "final_state": "S0",
    }


def test_empty_input_sequence():
    result = simulate_machine(load_sample("simple_moore.json"), [])
    assert result["states"] == ["S0"] and result["outputs"] == []
    assert result["initial_output"] == "idle" and result["final_state"] == "S0"


def test_unknown_input_symbol():
    with pytest.raises(FSMError, match="Input #2 'kick'"):
        simulate_machine(load_sample("vending_mealy.json"), ["coin", "kick"])


def test_inputs_must_be_a_list():
    with pytest.raises(FSMError):
        simulate_machine(load_sample("vending_mealy.json"), "coin")


def test_missing_transition_raises():
    m = load_sample("vending_mealy.json")
    m["transitions"].pop()
    with pytest.raises(FSMError, match="incomplete"):
        simulate_machine(m, ["coin", "select"])


def test_invalid_machine_raises_with_all_errors():
    m = load_sample("vending_mealy.json")
    m["initial_state"] = "Z"
    m["transitions"].append(dict(m["transitions"][0]))
    with pytest.raises(FSMError) as info:
        simulate_machine(m, [])
    assert len(info.value.errors) >= 2
