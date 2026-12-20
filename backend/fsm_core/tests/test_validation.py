from .. import validate_machine
from .helpers import load_sample


def test_samples_are_valid_and_complete():
    for name in ("vending_mealy.json", "simple_moore.json"):
        report = validate_machine(load_sample(name))
        assert report["valid"] and report["complete"] and report["deterministic"]
        assert report["errors"] == [] and report["warnings"] == []


def test_not_a_dict_and_missing_fields():
    assert not validate_machine([])["valid"]
    report = validate_machine({})
    assert not report["valid"]
    assert any("'transitions'" in e for e in report["errors"])


def test_bad_type_and_initial_state():
    m = load_sample("vending_mealy.json")
    m["type"] = "melay"
    assert any("'type'" in e for e in validate_machine(m)["errors"])
    m = load_sample("vending_mealy.json")
    m["initial_state"] = "Nope"
    assert any("initial_state" in e for e in validate_machine(m)["errors"])


def test_unknown_state_input_output():
    m = load_sample("vending_mealy.json")
    m["transitions"][0]["to"] = "S9"
    m["transitions"][1]["input"] = "kick"
    m["transitions"][2]["output"] = "boom"
    errors = " ".join(validate_machine(m)["errors"])
    assert "S9" in errors and "kick" in errors and "boom" in errors


def test_mealy_transition_needs_output_and_moore_state_needs_output():
    m = load_sample("vending_mealy.json")
    del m["transitions"][0]["output"]
    assert any("no output" in e for e in validate_machine(m)["errors"])
    m = load_sample("simple_moore.json")
    del m["states"][0]["output"]
    assert any("no output" in e for e in validate_machine(m)["errors"])


def test_duplicate_state_and_symbols():
    m = load_sample("simple_moore.json")
    m["states"].append({"id": "S0", "output": "idle"})
    m["inputs"].append("start")
    errors = " ".join(validate_machine(m)["errors"])
    assert "Duplicate state id 'S0'" in errors and "Duplicate symbol 'start'" in errors


def test_nondeterministic_is_error():
    m = load_sample("vending_mealy.json")
    m["transitions"].append({"from": "S0", "input": "coin", "to": "S0", "output": "wait"})
    report = validate_machine(m)
    assert not report["valid"] and not report["deterministic"]
    assert any("Nondeterministic" in e for e in report["errors"])


def test_incomplete_is_reported_not_fixed():
    m = load_sample("vending_mealy.json")
    removed = m["transitions"].pop()
    report = validate_machine(m)
    assert report["valid"] and not report["complete"]
    assert report["missing_transitions"] == [{"from": removed["from"], "input": removed["input"]}]
    assert any("Incomplete" in w for w in report["warnings"])
    assert len(m["transitions"]) == 3  # input untouched


def test_unreachable_and_unused_output_warnings():
    m = load_sample("simple_moore.json")
    m["states"].append({"id": "S2", "output": "idle"})
    m["transitions"] += [
        {"from": "S2", "input": "start", "to": "S2"},
        {"from": "S2", "input": "stop", "to": "S2"},
    ]
    m["outputs"].append("spare")
    warnings = " ".join(validate_machine(m)["warnings"])
    assert "unreachable" in warnings and "'spare'" in warnings


def test_ignored_fields_warn():
    m = load_sample("simple_moore.json")
    m["transitions"][0]["output"] = "idle"
    assert any("ignored" in w for w in validate_machine(m)["warnings"])
