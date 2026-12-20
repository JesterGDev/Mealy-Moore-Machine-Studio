import pytest

from .. import (FSMError, compose_machines, convert_machine, get_test_helpers,
                minimize_machine, simulate_machine, validate_machine)
from .helpers import all_sequences, load_sample, random_machine

SEEDS = range(25)


def same_outputs(a, b, max_len=6):
    for seq in all_sequences(a["inputs"], max_len):
        ra, rb = simulate_machine(a, seq), simulate_machine(b, seq)
        if ra["outputs"] != rb["outputs"]:
            return False
    return True


def same_behavior(a, b, max_len=6):
    return same_outputs(a, b, max_len) and (
        simulate_machine(a, [])["initial_output"] == simulate_machine(b, [])["initial_output"]
    )


# ---- minimization -------------------------------------------------------

@pytest.mark.parametrize("mtype", ["mealy", "moore"])
def test_minimize_preserves_behavior(mtype):
    for seed in SEEDS:
        machine = random_machine(seed, mtype)
        result = minimize_machine(machine)
        assert validate_machine(result["machine"])["valid"]
        assert same_behavior(machine, result["machine"])
        assert result["minimized_state_count"] == len(result["machine"]["states"])
        assert result["minimized_state_count"] <= result["original_state_count"]


@pytest.mark.parametrize("mtype", ["mealy", "moore"])
def test_minimize_is_minimal(mtype):
    for seed in SEEDS:
        once = minimize_machine(random_machine(seed, mtype))["machine"]
        again = minimize_machine(once)
        assert again["minimized_state_count"] == again["original_state_count"]


def test_minimize_merges_equivalent_and_removes_unreachable():
    m = load_sample("simple_moore.json")
    m["states"] += [{"id": "S2", "output": "idle"}, {"id": "S3", "output": "running"},
                    {"id": "S4", "output": "idle"}]
    m["transitions"] = [
        {"from": "S0", "input": "start", "to": "S3"}, {"from": "S0", "input": "stop", "to": "S2"},
        {"from": "S1", "input": "start", "to": "S1"}, {"from": "S1", "input": "stop", "to": "S0"},
        {"from": "S2", "input": "start", "to": "S1"}, {"from": "S2", "input": "stop", "to": "S0"},
        {"from": "S3", "input": "start", "to": "S3"}, {"from": "S3", "input": "stop", "to": "S0"},
        {"from": "S4", "input": "start", "to": "S4"}, {"from": "S4", "input": "stop", "to": "S4"},
    ]
    result = minimize_machine(m)
    assert result["original_state_count"] == 5
    assert result["minimized_state_count"] == 2
    assert result["removed_unreachable"] == ["S4"]
    assert sorted(map(sorted, result["merged_states"])) == [["S0", "S2"], ["S1", "S3"]]
    assert result["machine"]["initial_state"] == "S0"
    assert same_behavior(m, result["machine"])


def test_minimize_incomplete_machine_keeps_missing_transitions():
    m = load_sample("vending_mealy.json")
    m["transitions"].pop()
    result = minimize_machine(m)
    assert result["minimized_state_count"] == 2
    assert len(result["machine"]["transitions"]) == 3


def test_minimize_rejects_invalid_machine():
    with pytest.raises(FSMError):
        minimize_machine({"type": "mealy"})


# ---- conversion ---------------------------------------------------------

@pytest.mark.parametrize("src,dst", [("mealy", "moore"), ("moore", "mealy")])
def test_conversion_preserves_outputs(src, dst):
    for seed in SEEDS:
        machine = random_machine(seed, src)
        converted = convert_machine(machine, dst)
        assert converted["type"] == dst
        assert validate_machine(converted)["valid"]
        assert same_outputs(machine, converted)


def test_conversion_roundtrips_minimal_size():
    for seed in SEEDS:
        for src in ("mealy", "moore"):
            machine = random_machine(seed, src)
            other = "moore" if src == "mealy" else "mealy"
            back = convert_machine(convert_machine(machine, other), src)
            assert same_outputs(machine, back)


def test_mealy_to_moore_conventions():
    converted = convert_machine(load_sample("vending_mealy.json"), "moore")
    assert simulate_machine(converted, [])["initial_output"] == "wait"  # first declared output
    custom = convert_machine(load_sample("vending_mealy.json"), "moore", initial_output="ready")
    assert simulate_machine(custom, [])["initial_output"] == "ready"
    with pytest.raises(FSMError):
        convert_machine(load_sample("vending_mealy.json"), "moore", initial_output="nope")


def test_moore_to_mealy_has_no_initial_output():
    converted = convert_machine(load_sample("simple_moore.json"), "mealy")
    assert simulate_machine(converted, ["start"])["initial_output"] is None
    assert all("output" not in s for s in converted["states"])


def test_conversion_same_type_returns_copy_and_bad_target():
    machine = load_sample("vending_mealy.json")
    copy = convert_machine(machine, "mealy")
    assert copy == machine and copy is not machine
    with pytest.raises(FSMError):
        convert_machine(machine, "mealie")


def test_conversion_does_not_mutate_input():
    machine = random_machine(1, "mealy")
    snapshot = repr(machine)
    convert_machine(machine, "moore")
    assert repr(machine) == snapshot


# ---- composition --------------------------------------------------------

@pytest.mark.parametrize("mtype", ["mealy", "moore"])
def test_composition_pairs_outputs(mtype):
    for seed in range(10):
        a, b = random_machine(seed, mtype), random_machine(seed + 100, mtype, n_states=4)
        combined = compose_machines(a, b)
        assert validate_machine(combined)["valid"]
        for seq in all_sequences(a["inputs"], 5):
            ra, rb, rc = (simulate_machine(x, seq) for x in (a, b, combined))
            assert rc["outputs"] == [f"{x}|{y}" for x, y in zip(ra["outputs"], rb["outputs"])]


def test_composition_moore_initial_output():
    m = load_sample("simple_moore.json")
    assert simulate_machine(compose_machines(m, m), [])["initial_output"] == "idle|idle"


def test_composition_rejects_different_types():
    with pytest.raises(FSMError, match="different types"):
        compose_machines(load_sample("vending_mealy.json"), load_sample("simple_moore.json"))


def test_composition_rejects_different_alphabets():
    a = random_machine(1, "mealy", inputs=("a", "b"))
    b = random_machine(2, "mealy", inputs=("a", "c"))
    with pytest.raises(FSMError) as info:
        compose_machines(a, b)
    assert "input alphabets" in info.value.errors[0] and "'b'" in info.value.errors[0]


def test_composition_rejects_invalid_machine():
    with pytest.raises(FSMError):
        compose_machines(load_sample("vending_mealy.json"), {"type": "mealy"})


def test_composition_incomplete_machine_drops_undefined_inputs():
    a = load_sample("vending_mealy.json")
    a["transitions"].pop()  # S1 --select--> missing
    combined = compose_machines(a, load_sample("vending_mealy.json"))
    with pytest.raises(FSMError, match="incomplete"):
        simulate_machine(combined, ["coin", "select"])


# ---- W/Wp helpers -------------------------------------------------------

def test_helpers_on_sample():
    h = get_test_helpers(load_sample("vending_mealy.json"))
    assert h["states"] == ["S0", "S1"]
    assert h["state_cover"] == {"S0": [], "S1": ["coin"]}
    assert h["characterization_set"] == [["select"]]
    assert h["identification_sets"] == {"S0": [["select"]], "S1": [["select"]]}
    assert h["transition_cover"] == [[], ["coin"], ["select"], ["coin", "coin"], ["coin", "select"]]


def test_helpers_distinguish_every_pair_on_random_minimal_machines():
    from .._model import load_machine
    from ..conformance_helpers import _trace

    for seed in SEEDS:
        for mtype in ("mealy", "moore"):
            machine = minimize_machine(random_machine(seed, mtype))["machine"]
            h = get_test_helpers(machine)
            m = load_machine(machine)
            for a in h["states"]:
                for b in h["states"]:
                    if a != b:
                        assert any(_trace(m, a, w) != _trace(m, b, w) for w in h["characterization_set"])
                        assert any(_trace(m, a, w) != _trace(m, b, w) for w in h["identification_sets"][a])


def test_helpers_reject_nonminimal_and_incomplete():
    m = load_sample("simple_moore.json")
    m["states"].append({"id": "S2", "output": "idle"})
    m["transitions"] += [{"from": "S2", "input": "start", "to": "S1"},
                         {"from": "S2", "input": "stop", "to": "S0"}]
    m["transitions"][1]["to"] = "S2"  # make S2 reachable and equivalent to S0
    with pytest.raises(FSMError, match="equivalent"):
        get_test_helpers(m)
    inc = load_sample("vending_mealy.json")
    inc["transitions"].pop()
    with pytest.raises(FSMError, match="complete"):
        get_test_helpers(inc)
