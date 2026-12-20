"""Mealy <-> Moore conversion."""

from collections import deque

from ._model import build_machine, clone, load_machine
from .errors import FSMError
from .validation import MACHINE_TYPES, MEALY, MOORE


def convert_machine(machine, target_type, initial_output=None):
    """Convert to ``target_type`` ('mealy' or 'moore') and return the new machine.

    Observable behavior is preserved under the shared convention: for every
    input sequence the ``outputs`` list is identical.

    Mealy -> Moore: states become (state, output-on-entry) pairs, built from
    the reachable part only. A Moore machine always has an output before any
    input, which a Mealy machine lacks, so the initial state gets a placeholder
    output: ``initial_output`` if given, otherwise the first declared output.

    Moore -> Mealy: each transition outputs the destination state's output;
    the initial state's output is dropped (a Mealy machine has none).
    """
    if target_type not in MACHINE_TYPES:
        raise FSMError(f"target_type must be 'mealy' or 'moore', got {target_type!r}.")
    m = load_machine(machine)
    if m.type == target_type:
        return clone(machine)
    if target_type == MOORE:
        return _mealy_to_moore(m, initial_output)
    return _moore_to_mealy(m)


def _moore_to_mealy(m):
    states = [(s, m.state_names[s], None) for s in m.state_ids]
    transitions = [
        (s, i, dest, out)
        for (s, i), (dest, _) in m.delta.items()
        for out in [m.state_output[dest]]
    ]
    return build_machine(
        MEALY, f"{m.name} (Mealy)".strip(), m.inputs, m.outputs, states, m.initial, transitions
    )


def _mealy_to_moore(m, initial_output):
    placeholder = m.outputs[0] if initial_output is None else initial_output
    if placeholder not in m.outputs:
        raise FSMError(f"initial_output {placeholder!r} is not in the machine's outputs.")
    start = (m.initial, placeholder)
    ids = {start: "S0"}
    order, queue, transitions = [start], deque([start]), []
    while queue:
        pair = queue.popleft()
        for i in m.inputs:
            entry = m.delta.get((pair[0], i))
            if entry is None:
                continue
            nxt = (entry[0], entry[1])
            if nxt not in ids:
                ids[nxt] = f"S{len(ids)}"
                order.append(nxt)
                queue.append(nxt)
            transitions.append((ids[pair], i, ids[nxt], None))
    states = [(ids[p], f"{m.state_names[p[0]]} / {p[1]}", p[1]) for p in order]
    return build_machine(
        MOORE, f"{m.name} (Moore)".strip(), m.inputs, m.outputs, states, ids[start], transitions
    )
