"""Executable FSM mutant generation and 50-mutant benchmark builder.

Supported fault categories:
- ``wrong_output``: alters a Mealy transition output or a Moore state output.
- ``wrong_next_state``: redirects a transition to a different destination state.
- ``wrong_initial_state``: changes ``initial_state`` to another state.
- ``added_state``: splits/clones a state into an extra state (n + 1 states)
  with a redirected incoming transition and a fault on an outgoing transition.

Every generated mutant is validated to be structurally valid, deterministic,
complete, unique, and provably non-equivalent to its reference machine.
"""

from __future__ import annotations

from collections import deque
import copy
import json
from typing import Any

from app.fsm_core import validate_machine

from .errors import ConformanceError

FAULT_CATEGORIES = (
    "wrong_output",
    "wrong_next_state",
    "wrong_initial_state",
    "added_state",
)


def _canonical_fingerprint(machine: dict[str, Any]) -> str:
    """Return a deterministic canonical JSON string for deduplicating mutants."""
    norm = {
        "type": machine["type"],
        "inputs": list(machine["inputs"]),
        "outputs": list(machine["outputs"]),
        "initial_state": machine["initial_state"],
        "states": sorted(
            [
                {"id": s["id"], "output": s.get("output")}
                for s in machine["states"]
            ],
            key=lambda s: s["id"],
        ),
        "transitions": sorted(
            [
                {
                    "from": t["from"],
                    "input": t["input"],
                    "to": t["to"],
                    "output": t.get("output"),
                }
                for t in machine["transitions"]
            ],
            key=lambda t: (t["from"], t["input"]),
        ),
    }
    return json.dumps(norm, sort_keys=True)


def are_machines_equivalent(machine_a: dict[str, Any], machine_b: dict[str, Any]) -> bool:
    """Exact equivalence check for two complete deterministic FSMs over the same alphabet.

    Returns True iff both machines produce identical ``initial_output`` (for Moore)
    and identical outputs for every finite input sequence.
    """
    if machine_a["type"] != machine_b["type"]:
        return False
    if list(machine_a["inputs"]) != list(machine_b["inputs"]):
        return False

    is_moore = machine_a["type"] == "moore"
    inputs = machine_a["inputs"]

    out_a = {s["id"]: s.get("output") for s in machine_a["states"]}
    out_b = {s["id"]: s.get("output") for s in machine_b["states"]}

    if is_moore and out_a[machine_a["initial_state"]] != out_b[machine_b["initial_state"]]:
        return False

    delta_a = {(t["from"], t["input"]): (t["to"], t.get("output")) for t in machine_a["transitions"]}
    delta_b = {(t["from"], t["input"]): (t["to"], t.get("output")) for t in machine_b["transitions"]}

    start = (machine_a["initial_state"], machine_b["initial_state"])
    visited = {start}
    queue = deque([start])

    while queue:
        sa, sb = queue.popleft()
        for sym in inputs:
            da, oa = delta_a[(sa, sym)]
            db, ob = delta_b[(sb, sym)]
            if is_moore:
                if out_a[da] != out_b[db]:
                    return False
            else:
                if oa != ob:
                    return False
            pair = (da, db)
            if pair not in visited:
                visited.add(pair)
                queue.append(pair)

    return True


def _validate_reference(machine: dict[str, Any]) -> None:
    report = validate_machine(machine)
    if not report["valid"] or not report["deterministic"] or not report["complete"]:
        raise ConformanceError(
            "Reference machine must be valid, deterministic, and complete before generating mutants.",
            errors=report["errors"] or report["warnings"],
        )


def _candidate_wrong_output(machine: dict[str, Any]) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    outputs: list[str] = list(machine["outputs"])
    if len(outputs) < 2:
        return candidates

    if machine["type"] == "mealy":
        for idx, tr in enumerate(machine["transitions"]):
            orig_out = tr["output"]
            for alt_out in outputs:
                if alt_out == orig_out:
                    continue
                mut = copy.deepcopy(machine)
                mut["transitions"][idx]["output"] = alt_out
                candidates.append(
                    {
                        "category": "wrong_output",
                        "extra_states": 0,
                        "description": (
                            f"Transition ({tr['from']}, {tr['input']}): "
                            f"output changed from '{orig_out}' to '{alt_out}'."
                        ),
                        "machine": mut,
                    }
                )
    else:
        for idx, st in enumerate(machine["states"]):
            orig_out = st["output"]
            for alt_out in outputs:
                if alt_out == orig_out:
                    continue
                mut = copy.deepcopy(machine)
                mut["states"][idx]["output"] = alt_out
                candidates.append(
                    {
                        "category": "wrong_output",
                        "extra_states": 0,
                        "description": (
                            f"State '{st['id']}': output changed from '{orig_out}' to '{alt_out}'."
                        ),
                        "machine": mut,
                    }
                )
    return candidates


def _candidate_wrong_next_state(machine: dict[str, Any]) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    state_ids = [s["id"] for s in machine["states"]]
    if len(state_ids) < 2:
        return candidates

    for idx, tr in enumerate(machine["transitions"]):
        orig_to = tr["to"]
        for alt_to in state_ids:
            if alt_to == orig_to:
                continue
            mut = copy.deepcopy(machine)
            mut["transitions"][idx]["to"] = alt_to
            candidates.append(
                {
                    "category": "wrong_next_state",
                    "extra_states": 0,
                    "description": (
                        f"Transition ({tr['from']}, {tr['input']}): "
                        f"destination changed from '{orig_to}' to '{alt_to}'."
                    ),
                    "machine": mut,
                }
            )
    return candidates


def _candidate_wrong_initial_state(machine: dict[str, Any]) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    orig_init = machine["initial_state"]
    for st in machine["states"]:
        alt_init = st["id"]
        if alt_init == orig_init:
            continue
        mut = copy.deepcopy(machine)
        mut["initial_state"] = alt_init
        candidates.append(
            {
                "category": "wrong_initial_state",
                "extra_states": 0,
                "description": (
                    f"Initial state changed from '{orig_init}' to '{alt_init}'."
                ),
                "machine": mut,
            }
        )
    return candidates


def _candidate_added_state(machine: dict[str, Any]) -> list[dict[str, Any]]:
    """Create n + 1 state mutants by cloning a target state and mutating one of its transitions."""
    candidates: list[dict[str, Any]] = []
    state_ids = [s["id"] for s in machine["states"]]
    state_map = {s["id"]: s for s in machine["states"]}
    outputs = list(machine["outputs"])

    for tr_idx, tr in enumerate(machine["transitions"]):
        target_id = tr["to"]
        extra_id = f"{target_id}_EXTRA"
        while extra_id in state_map:
            extra_id += "_"

        # Base machine with extra state cloned from target_id and incoming transition redirected.
        base = copy.deepcopy(machine)
        cloned_state = copy.deepcopy(state_map[target_id])
        cloned_state["id"] = extra_id
        cloned_state["name"] = f"{cloned_state.get('name', target_id)} (Mutant Copy)"
        base["states"].append(cloned_state)
        base["transitions"][tr_idx]["to"] = extra_id

        # Copy all outgoing transitions of target_id onto extra_id.
        extra_transitions: list[dict[str, Any]] = []
        for orig_tr in machine["transitions"]:
            if orig_tr["from"] == target_id:
                new_tr = copy.deepcopy(orig_tr)
                new_tr["from"] = extra_id
                extra_transitions.append(new_tr)
        base["transitions"].extend(extra_transitions)

        # Mutate one outgoing transition of extra_id so the added state is non-equivalent.
        start_idx = len(machine["transitions"])
        for offset in range(len(extra_transitions)):
            ext_tr = base["transitions"][start_idx + offset]
            if machine["type"] == "mealy" and len(outputs) >= 2:
                alt_out = next(o for o in outputs if o != ext_tr["output"])
                mut = copy.deepcopy(base)
                mut["transitions"][start_idx + offset]["output"] = alt_out
                candidates.append(
                    {
                        "category": "added_state",
                        "extra_states": 1,
                        "description": (
                            f"Added state '{extra_id}' (clone of '{target_id}') reached via "
                            f"({tr['from']}, {tr['input']}); on '{ext_tr['input']}', "
                            f"output changed from '{ext_tr['output']}' to '{alt_out}'."
                        ),
                        "machine": mut,
                    }
                )
                break
            elif len(state_ids) >= 2:
                alt_to = next(sid for sid in state_ids if sid != ext_tr["to"])
                mut = copy.deepcopy(base)
                mut["transitions"][start_idx + offset]["to"] = alt_to
                candidates.append(
                    {
                        "category": "added_state",
                        "extra_states": 1,
                        "description": (
                            f"Added state '{extra_id}' (clone of '{target_id}') reached via "
                            f"({tr['from']}, {tr['input']}); on '{ext_tr['input']}', "
                            f"destination changed from '{ext_tr['to']}' to '{alt_to}'."
                        ),
                        "machine": mut,
                    }
                )
                break
    return candidates


def generate_mutants(
    machine: dict[str, Any],
    max_mutants: int | None = None,
    categories: tuple[str, ...] = FAULT_CATEGORIES,
    id_prefix: str = "M",
    start_index: int = 1,
) -> list[dict[str, Any]]:
    """Generate distinct, valid, complete, non-equivalent mutants for ``machine``.

    Returns a list of mutant records:
    ``{"id", "source_machine", "machine_type", "category", "extra_states",
       "description", "machine"}``.
    """
    _validate_reference(machine)
    for cat in categories:
        if cat not in FAULT_CATEGORIES:
            raise ConformanceError(
                f"Unknown fault category {cat!r}. Expected one of: {', '.join(FAULT_CATEGORIES)}."
            )

    generators = {
        "wrong_output": _candidate_wrong_output,
        "wrong_next_state": _candidate_wrong_next_state,
        "wrong_initial_state": _candidate_wrong_initial_state,
        "added_state": _candidate_added_state,
    }

    # Gather valid, unique, non-equivalent candidates per category.
    buckets: dict[str, list[dict[str, Any]]] = {}
    seen_fingerprints: set[str] = {_canonical_fingerprint(machine)}

    for cat in categories:
        cat_list: list[dict[str, Any]] = []
        for cand in generators[cat](machine):
            mut_machine = cand["machine"]
            fp = _canonical_fingerprint(mut_machine)
            if fp in seen_fingerprints:
                continue
            report = validate_machine(mut_machine)
            if not (report["valid"] and report["deterministic"] and report["complete"]):
                continue
            if are_machines_equivalent(machine, mut_machine):
                continue
            seen_fingerprints.add(fp)
            cat_list.append(cand)
        buckets[cat] = cat_list

    # Round-robin across categories so every category is well represented.
    selected: list[dict[str, Any]] = []
    indices = {cat: 0 for cat in categories}
    while True:
        progressed = False
        for cat in categories:
            if max_mutants is not None and len(selected) >= max_mutants:
                break
            idx = indices[cat]
            if idx < len(buckets[cat]):
                selected.append(buckets[cat][idx])
                indices[cat] = idx + 1
                progressed = True
        if not progressed or (max_mutants is not None and len(selected) >= max_mutants):
            break

    mutants: list[dict[str, Any]] = []
    source_name = machine.get("name", "Unnamed Machine")
    for offset, item in enumerate(selected):
        mut_id = f"{id_prefix}{start_index + offset:03d}"
        mutants.append(
            {
                "id": mut_id,
                "source_machine": source_name,
                "machine_type": machine["type"],
                "category": item["category"],
                "extra_states": item["extra_states"],
                "description": item["description"],
                "machine": item["machine"],
            }
        )
    return mutants


def build_fifty_mutant_benchmark(
    machines: list[dict[str, Any]],
    total_mutants: int = 50,
) -> list[dict[str, Any]]:
    """Build a balanced benchmark of ``total_mutants`` (default 50) distinct mutants.

    Distributes mutants evenly across the supplied reference machines and across
    all four fault categories (``wrong_output``, ``wrong_next_state``,
    ``wrong_initial_state``, ``added_state``).
    """
    if not machines:
        raise ConformanceError("At least one reference machine is required to build mutants.")
    if isinstance(total_mutants, bool) or not isinstance(total_mutants, int) or total_mutants < 1:
        raise ConformanceError("'total_mutants' must be a positive integer.")

    per_machine_pools: list[list[dict[str, Any]]] = [
        generate_mutants(m, max_mutants=None) for m in machines
    ]

    # Round-robin across machines so every controller example contributes fairly.
    selected: list[dict[str, Any]] = []
    seen_fps: set[str] = set()
    cursors = [0] * len(machines)

    while len(selected) < total_mutants:
        progressed = False
        for m_idx, pool in enumerate(per_machine_pools):
            if len(selected) >= total_mutants:
                break
            while cursors[m_idx] < len(pool):
                cand = pool[cursors[m_idx]]
                cursors[m_idx] += 1
                fp = (cand["source_machine"], _canonical_fingerprint(cand["machine"]))
                if fp not in seen_fps:
                    seen_fps.add(fp)
                    selected.append(cand)
                    progressed = True
                    break
        if not progressed:
            break

    if len(selected) < total_mutants:
        raise ConformanceError(
            f"Could only generate {len(selected)} distinct non-equivalent mutants, "
            f"fewer than requested {total_mutants}."
        )

    # Assign sequential benchmark IDs M001..M050.
    width = max(3, len(str(len(selected))))
    benchmark: list[dict[str, Any]] = []
    for idx, item in enumerate(selected, 1):
        record = dict(item)
        record["id"] = f"M{idx:0{width}d}"
        benchmark.append(record)
    return benchmark
