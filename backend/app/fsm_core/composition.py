"""Synchronous (parallel) composition."""

from collections import deque

from ._model import build_machine, load_machine
from .errors import FSMError

OUTPUT_SEPARATOR = "|"


def compose_machines(machine_a, machine_b):
    """Return the synchronous product of two machines.

    Both machines receive every input at the same time. A composite state is a
    pair (state of A, state of B), built from the reachable part only. The
    composite output is ``"<out_a>|<out_b>"`` (Mealy: per transition; Moore: per
    state), so composite behavior is the pairing of the two output streams.

    Compatible means: both valid, the same type, and the same input alphabet.
    Otherwise FSMError lists every incompatibility (convert one machine with
    ``convert_machine`` if only the types differ). If either machine lacks a
    transition for an input, the composite has none for it either.
    """
    a, b = load_machine(machine_a), load_machine(machine_b)
    problems = []
    if a.type != b.type:
        problems.append(
            f"Machines have different types ({a.type} vs {b.type}); convert one first."
        )
    if set(a.inputs) != set(b.inputs):
        only_a = sorted(set(a.inputs) - set(b.inputs))
        only_b = sorted(set(b.inputs) - set(a.inputs))
        problems.append(
            "Machines have different input alphabets"
            f" (only in A: {only_a or 'none'}; only in B: {only_b or 'none'})."
        )
    if problems:
        raise FSMError("Machines are not compatible: " + problems[0], problems)

    def join(x, y):
        return f"{x}{OUTPUT_SEPARATOR}{y}"

    start = (a.initial, b.initial)
    ids = {start: "S0"}
    order, queue, transitions = [start], deque([start]), []
    while queue:
        pair = queue.popleft()
        for i in a.inputs:
            sa, sb = a.observe(pair[0], i), b.observe(pair[1], i)
            if sa is None or sb is None:
                continue
            nxt = (sa[0], sb[0])
            if nxt not in ids:
                ids[nxt] = f"S{len(ids)}"
                order.append(nxt)
                queue.append(nxt)
            transitions.append((ids[pair], i, ids[nxt], join(sa[1], sb[1])))

    def state_output(pair):
        return join(a.state_output[pair[0]], b.state_output[pair[1]]) if a.is_moore else None

    states = [
        (ids[p], f"{a.state_names[p[0]]} x {b.state_names[p[1]]}", state_output(p)) for p in order
    ]
    outputs = []
    for value in [s[2] for s in states] + [t[3] for t in transitions]:
        if value is not None and value not in outputs:
            outputs.append(value)
    return build_machine(
        a.type, f"{a.name} || {b.name}", a.inputs, outputs, states, ids[start], transitions
    )
