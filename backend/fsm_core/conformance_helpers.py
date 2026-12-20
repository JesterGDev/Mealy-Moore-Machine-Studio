"""Helper data for W-method / Wp-method generation (proposed; confirm with Talha)."""

from collections import deque

from ._model import load_machine
from .errors import FSMError


def get_test_helpers(machine):
    """Return the building blocks W/Wp suites are made of.

    Requires a valid, deterministic machine that is complete and minimal over
    its reachable states; otherwise raises FSMError saying what to fix. Input
    sequences are lists of input symbols; ``[]`` is the empty sequence.

    Returns::

        {"states": [reachable ids, BFS order],
         "unreachable_states": [ids],
         "state_cover": {state: shortest access sequence},
         "transition_cover": [sequences: [] plus state_cover[s] + [i] for all s, i],
         "characterization_set": [sequences W that distinguish every state pair],
         "identification_sets": {state: subset of W distinguishing it from all others}}

    Distinguishing uses the shared convention: for Moore machines the trace of
    a state starts with its own output, so ``[]`` can distinguish two states by
    output alone (it is observed as the last output of the access sequence).
    """
    m = load_machine(machine)
    states = m.reachable()
    missing = [(s, i) for s in states for i in m.inputs if (s, i) not in m.delta]
    if missing:
        s, i = missing[0]
        raise FSMError(
            f"Machine must be complete: state '{s}' has no transition on '{i}'"
            f"{' (and others)' if len(missing) > 1 else ''}."
        )

    cover = {m.initial: []}
    queue = deque([m.initial])
    while queue:
        s = queue.popleft()
        for i in m.inputs:
            dest = m.delta[(s, i)][0]
            if dest not in cover:
                cover[dest] = cover[s] + [i]
                queue.append(dest)

    transition_cover, seen = [], set()
    for seq in [[]] + [cover[s] + [i] for s in states for i in m.inputs]:
        if tuple(seq) not in seen:
            seen.add(tuple(seq))
            transition_cover.append(seq)

    found = []
    for x, a in enumerate(states):
        for b in states[x + 1:]:
            seq = _distinguish(m, a, b)
            if seq is None:
                raise FSMError(
                    f"States '{a}' and '{b}' are equivalent; call minimize_machine first."
                )
            if seq not in found:
                found.append(seq)
    # A sequence that is a proper prefix of another in the set is redundant.
    pruned = [
        w for w in found if not any(len(o) > len(w) and o[: len(w)] == w for o in found)
    ] or [[]]
    pruned.sort(key=lambda w: (len(w), [m.inputs.index(x) for x in w]))

    ident = {}
    for s in states:
        chosen = []
        for other in states:
            if other == s or any(_trace(m, s, w) != _trace(m, other, w) for w in chosen):
                continue
            chosen.append(next(w for w in pruned if _trace(m, s, w) != _trace(m, other, w)))
        ident[s] = chosen or [[]]

    return {
        "states": states,
        "unreachable_states": [s for s in m.state_ids if s not in set(states)],
        "state_cover": cover,
        "transition_cover": transition_cover,
        "characterization_set": pruned,
        "identification_sets": ident,
    }


def _trace(m, state, seq):
    trace = [m.state_output[state]] if m.is_moore else []
    for symbol in seq:
        state, out = m.observe(state, symbol)
        trace.append(out)
    return trace


def _distinguish(m, a, b):
    """Shortest input sequence with differing traces, or None if equivalent."""
    if m.is_moore and m.state_output[a] != m.state_output[b]:
        return []
    seen, queue = {(a, b)}, deque([(a, b, [])])
    while queue:
        p, q, seq = queue.popleft()
        for i in m.inputs:
            (dp, op), (dq, oq) = m.observe(p, i), m.observe(q, i)
            if op != oq:
                return seq + [i]
            if (dp, dq) not in seen:
                seen.add((dp, dq))
                queue.append((dp, dq, seq + [i]))
    return None
