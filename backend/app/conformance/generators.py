"""Conformance test suite generators: W-method, Wp-method, and seeded random testing.

All expected outputs are computed via ``app.fsm_core.simulate_machine`` so there
is a single source of truth for Mealy and Moore output semantics.
"""

from __future__ import annotations

from itertools import product
import random
from typing import Any

from app.fsm_core import (
    FSMError,
    get_test_helpers,
    simulate_machine,
    validate_machine,
)

from .errors import ConformanceError

SUPPORTED_METHODS = ("w", "wp", "random")

W_METHOD_ASSUMPTIONS = [
    "Reference FSM must be structurally valid and deterministic.",
    "Reference FSM must be complete (every state has a transition for every input).",
    "Reference FSM must be minimal (all states reachable and pairwise distinguishable).",
    "Implementation under test (IUT) is assumed to have at most n + extra_states states.",
    "Each test case starts from a reliable reset to initial_state.",
]

WP_METHOD_ASSUMPTIONS = [
    "Reference FSM must be structurally valid and deterministic.",
    "Reference FSM must be complete (every state has a transition for every input).",
    "Reference FSM must be minimal (all states reachable and pairwise distinguishable).",
    "Phase 1 identifies all states using S . Sigma^(<=extra_states) . W.",
    "Phase 2 verifies remaining transitions using (P \\ S) . Sigma^(<=extra_states) . W_q.",
    "Implementation under test (IUT) is assumed to have at most n + extra_states states.",
    "Each test case starts from a reliable reset to initial_state.",
]

RANDOM_ASSUMPTIONS = [
    "Reference FSM must be structurally valid, deterministic, and complete.",
    "Sequences are generated uniformly at random using an explicit recorded seed.",
    "Random testing provides a reproducible baseline without formal completeness guarantees.",
    "Each test case starts from a reliable reset to initial_state.",
]


def generate_tests(
    machine: dict[str, Any],
    method: str,
    options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a conformance test suite for ``machine`` using ``method``.

    Parameters
    ----------
    machine:
        FSM dictionary conforming to the shared JSON schema (v1).
    method:
        One of ``"w"``, ``"wp"``, or ``"random"``.
    options:
        Method-specific options:
        - For ``"w"`` / ``"wp"``: ``{"extra_states": int >= 0}`` (default ``0``).
        - For ``"random"``: ``{"num_tests": int >= 1, "max_length": int >= 1,
          "min_length": int >= 1, "seed": int}``.

    Returns
    -------
    dict
        Matches ``POST /api/tests/generate`` contract with ``tests``,
        ``total_tests``, ``warnings``, plus ``method``, ``options``, and
        ``metadata``.
    """
    if not isinstance(method, str) or method.strip().lower() not in SUPPORTED_METHODS:
        raise ConformanceError(
            f"Unsupported test generation method {method!r}. "
            f"Expected one of: {', '.join(SUPPORTED_METHODS)}."
        )
    normalized_method = method.strip().lower()

    if options is None:
        opts: dict[str, Any] = {}
    elif isinstance(options, dict):
        opts = dict(options)
    else:
        raise ConformanceError("'options' must be a JSON object (dict) or None.")

    if normalized_method in ("w", "wp"):
        return _generate_formal_suite(machine, normalized_method, opts)
    return _generate_random_suite(machine, opts)


def _check_base_eligibility(machine: dict[str, Any], method: str) -> tuple[dict[str, Any], list[str]]:
    """Validate that ``machine`` is valid, deterministic, and complete."""
    report = validate_machine(machine)
    problems: list[str] = []

    if not report["valid"]:
        problems.extend(report["errors"])
    if not report["deterministic"]:
        problems.append("Machine must be deterministic for conformance test generation.")
    if not report["complete"]:
        missing_count = len(report["missing_transitions"])
        problems.append(
            f"Machine must be complete for '{method}' testing "
            f"({missing_count} missing transition(s) detected). "
            "Add the missing transitions before generating tests."
        )

    if problems:
        raise ConformanceError(
            f"Machine does not meet preconditions for '{method}' testing: {problems[0]}",
            errors=problems,
        )
    return report, list(report["warnings"])


def _parse_non_negative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ConformanceError(f"Option '{name}' must be a non-negative integer, got {value!r}.")
    return value


def _parse_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ConformanceError(f"Option '{name}' must be a positive integer, got {value!r}.")
    return value


def _sigma_up_to(alphabet: list[str], max_len: int) -> list[list[str]]:
    """Return Sigma^(<=max_len) = {epsilon} U Sigma^1 U ... U Sigma^max_len."""
    sequences: list[list[str]] = [[]]
    for length in range(1, max_len + 1):
        for combo in product(alphabet, repeat=length):
            sequences.append(list(combo))
    return sequences


def _prefix_reduce(sequences: list[list[str]], alphabet: list[str]) -> list[list[str]]:
    """Remove duplicate sequences and proper prefixes, returning a sorted list.

    If sequence ``u`` is a proper prefix of ``v``, running ``v`` from the
    initial state already observes all outputs (including Moore ``initial_output``)
    produced by ``u``.
    """
    unique = {tuple(seq) for seq in sequences}
    # A sequence is kept iff it is not a proper prefix of another sequence in the set.
    # Sort longest-first and insert into a prefix set for O(total_length) reduction.
    ordered_desc = sorted(unique, key=lambda s: (-len(s), s))
    covered_prefixes: set[tuple[str, ...]] = set()
    reduced: list[tuple[str, ...]] = []
    for seq in ordered_desc:
        if seq in covered_prefixes:
            continue
        reduced.append(seq)
        for prefix_len in range(len(seq) + 1):
            covered_prefixes.add(seq[:prefix_len])

    symbol_rank = {sym: idx for idx, sym in enumerate(alphabet)}
    reduced.sort(key=lambda s: (len(s), [symbol_rank[sym] for sym in s]))
    return [list(seq) for seq in reduced]


def _build_test_cases(machine: dict[str, Any], sequences: list[list[str]]) -> list[dict[str, Any]]:
    """Attach IDs and reference expected outputs from ``fsm_core.simulate_machine``."""
    width = max(3, len(str(len(sequences))))
    tests: list[dict[str, Any]] = []
    for idx, seq in enumerate(sequences, 1):
        sim = simulate_machine(machine, seq)
        tests.append(
            {
                "id": f"T{idx:0{width}d}",
                "inputs": list(seq),
                "expected": {
                    "initial_output": sim["initial_output"],
                    "outputs": list(sim["outputs"]),
                },
            }
        )
    return tests


def _generate_formal_suite(
    machine: dict[str, Any],
    method: str,
    options: dict[str, Any],
) -> dict[str, Any]:
    """Generate a W-method or Wp-method conformance test suite."""
    _, warnings = _check_base_eligibility(machine, method)

    extra_states = _parse_non_negative_int(options.get("extra_states", 0), "extra_states")

    try:
        helpers = get_test_helpers(machine)
    except FSMError as exc:
        raise ConformanceError(
            f"Machine does not meet '{method}' preconditions: {exc.message} "
            "Minimize the machine first or use 'random' testing instead.",
            errors=exc.errors,
        ) from exc

    if helpers["unreachable_states"]:
        unreachable = ", ".join(helpers["unreachable_states"])
        msg = (
            f"Machine is not minimal: unreachable state(s) detected ({unreachable}). "
            "Call minimize_machine first before running W/Wp test generation, "
            "or use 'random' testing instead."
        )
        raise ConformanceError(msg, errors=[msg])

    inputs: list[str] = list(machine["inputs"])
    state_cover_map: dict[str, list[str]] = helpers["state_cover"]
    state_cover_seqs: list[list[str]] = [state_cover_map[s] for s in helpers["states"]]
    transition_cover: list[list[str]] = helpers["transition_cover"]
    w_set: list[list[str]] = helpers["characterization_set"]
    ident_sets: dict[str, list[list[str]]] = helpers["identification_sets"]

    middle_seqs = _sigma_up_to(inputs, extra_states)

    if method == "w":
        # Chow's W-method: P . Sigma^(<=k) . W
        raw_sequences = [
            p + z + w
            for p in transition_cover
            for z in middle_seqs
            for w in w_set
        ]
        assumptions = list(W_METHOD_ASSUMPTIONS)
    else:
        # Fujiwara et al.'s Wp-method:
        # Phase 1: S . Sigma^(<=k) . W
        # Phase 2: union over r in (P \ S), z in Sigma^(<=k) of {r . z} . W_{delta*(q0, r.z)}
        state_cover_set = {tuple(seq) for seq in state_cover_seqs}
        remaining_transitions = [
            p for p in transition_cover if tuple(p) not in state_cover_set
        ]
        phase1 = [
            s_seq + z + w
            for s_seq in state_cover_seqs
            for z in middle_seqs
            for w in w_set
        ]
        phase2: list[list[str]] = []
        for r_seq in remaining_transitions:
            for z in middle_seqs:
                prefix = r_seq + z
                reached_state = simulate_machine(machine, prefix)["final_state"]
                for w in ident_sets[reached_state]:
                    phase2.append(prefix + w)
        raw_sequences = phase1 + phase2
        assumptions = list(WP_METHOD_ASSUMPTIONS)

    reduced_sequences = _prefix_reduce(raw_sequences, inputs)
    tests = _build_test_cases(machine, reduced_sequences)
    total_input_length = sum(len(t["inputs"]) for t in tests)

    return {
        "tests": tests,
        "total_tests": len(tests),
        "warnings": warnings,
        "method": method,
        "options": {"extra_states": extra_states},
        "metadata": {
            "machine_name": machine.get("name", ""),
            "machine_type": machine["type"],
            "state_count": len(helpers["states"]),
            "extra_states": extra_states,
            "total_input_length": total_input_length,
            "raw_sequence_count": len(raw_sequences),
            "state_cover_size": len(state_cover_seqs),
            "transition_cover_size": len(transition_cover),
            "characterization_set_size": len(w_set),
            "characterization_set": [list(w) for w in w_set],
            "identification_sets": {
                s: [list(w) for w in ws] for s, ws in ident_sets.items()
            },
            "assumptions": assumptions,
            "seed": None,
        },
    }


def _generate_random_suite(
    machine: dict[str, Any],
    options: dict[str, Any],
) -> dict[str, Any]:
    """Generate a reproducible seeded random test suite."""
    _, warnings = _check_base_eligibility(machine, "random")

    num_tests = _parse_positive_int(options.get("num_tests", 20), "num_tests")
    max_length = _parse_positive_int(options.get("max_length", 10), "max_length")
    min_length = _parse_positive_int(options.get("min_length", 1), "min_length")
    if min_length > max_length:
        raise ConformanceError(
            f"Option 'min_length' ({min_length}) cannot exceed 'max_length' ({max_length})."
        )

    seed = options.get("seed", 42)
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ConformanceError(f"Option 'seed' must be an integer, got {seed!r}.")

    rng = random.Random(seed)
    inputs: list[str] = list(machine["inputs"])
    sequences: list[list[str]] = []
    for _ in range(num_tests):
        length = rng.randint(min_length, max_length)
        sequences.append([rng.choice(inputs) for _ in range(length)])

    tests = _build_test_cases(machine, sequences)
    total_input_length = sum(len(t["inputs"]) for t in tests)

    return {
        "tests": tests,
        "total_tests": len(tests),
        "warnings": warnings,
        "method": "random",
        "options": {
            "num_tests": num_tests,
            "min_length": min_length,
            "max_length": max_length,
            "seed": seed,
        },
        "metadata": {
            "machine_name": machine.get("name", ""),
            "machine_type": machine["type"],
            "state_count": len(machine["states"]),
            "extra_states": None,
            "total_input_length": total_input_length,
            "assumptions": list(RANDOM_ASSUMPTIONS),
            "seed": seed,
        },
    }
