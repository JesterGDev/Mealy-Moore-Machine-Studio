"""Minimization by partition refinement."""

from ._model import build_machine, load_machine


def minimize_machine(machine):
    """Return an equivalent machine with the fewest states.

    Unreachable states are removed first. A missing transition counts as
    observable behavior, so incomplete machines are minimized without adding
    transitions. Returns::

        {"machine": <shared-format dict>,
         "original_state_count": int,      # all states in the input
         "minimized_state_count": int,
         "removed_unreachable": [state ids],
         "merged_states": [[ids merged into one state], ...]}
    """
    m = load_machine(machine)
    reach = set(m.reachable())
    kept = [s for s in m.state_ids if s in reach]
    removed = [s for s in m.state_ids if s not in reach]

    # Initial partition: Moore states by their own output, Mealy all together.
    block = _renumber({s: (m.state_output.get(s),) for s in kept}, kept)
    while True:
        sig = {
            s: (block[s], tuple(_step_key(m, s, i, block) for i in m.inputs)) for s in kept
        }
        new_block = _renumber(sig, kept)
        if len(set(new_block.values())) == len(set(block.values())):
            break
        block = new_block

    groups = {}
    for s in kept:
        groups.setdefault(block[s], []).append(s)
    rep = {b: (m.initial if m.initial in members else members[0]) for b, members in groups.items()}
    rep_of = {s: rep[block[s]] for s in kept}
    reps = [s for s in kept if rep_of[s] == s]

    states = [(s, m.state_names[s], m.state_output.get(s)) for s in reps]
    transitions = []
    for s in reps:
        for i in m.inputs:
            entry = m.delta.get((s, i))
            if entry:
                transitions.append((s, i, rep_of[entry[0]], entry[1]))
    result = build_machine(
        m.type, f"{m.name} (minimized)".strip(), m.inputs, m.outputs, states, rep_of[m.initial], transitions
    )
    return {
        "machine": result,
        "original_state_count": len(m.state_ids),
        "minimized_state_count": len(reps),
        "removed_unreachable": removed,
        "merged_states": [g for g in groups.values() if len(g) > 1],
    }


def _step_key(m, state, symbol, block):
    step = m.observe(state, symbol)
    return None if step is None else (block[step[0]], step[1])


def _renumber(keys, order):
    """Map each state to a block index numbered by first appearance."""
    index, out = {}, {}
    for s in order:
        out[s] = index.setdefault(keys[s], len(index))
    return out
