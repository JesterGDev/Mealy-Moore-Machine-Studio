"""Private internal representation. Not part of the public interface."""

import copy
from collections import deque

from .errors import FSMError
from .validation import MEALY, MOORE, validate_machine


class Machine:
    """Validated, deterministic view of a machine dictionary."""

    def __init__(self, raw):
        self.type = raw["type"]
        self.name = raw.get("name", "")
        self.inputs = list(raw["inputs"])
        self.outputs = list(raw["outputs"])
        self.state_ids = [s["id"] for s in raw["states"]]
        self.state_names = {s["id"]: s.get("name") or s["id"] for s in raw["states"]}
        self.initial = raw["initial_state"]
        self.state_output = (
            {s["id"]: s["output"] for s in raw["states"]} if self.type == MOORE else {}
        )
        self.delta = {
            (t["from"], t["input"]): (t["to"], t.get("output")) for t in raw["transitions"]
        }

    @property
    def is_moore(self):
        return self.type == MOORE

    @property
    def initial_output(self):
        return self.state_output[self.initial] if self.is_moore else None

    def observe(self, state, symbol):
        """Return (destination, observable output) or None if undefined."""
        entry = self.delta.get((state, symbol))
        if entry is None:
            return None
        dest, out = entry
        return dest, (self.state_output[dest] if self.is_moore else out)

    def reachable(self):
        """Reachable state ids in breadth-first order."""
        order, seen, queue = [self.initial], {self.initial}, deque([self.initial])
        while queue:
            cur = queue.popleft()
            for i in self.inputs:
                step = self.observe(cur, i)
                if step and step[0] not in seen:
                    seen.add(step[0])
                    order.append(step[0])
                    queue.append(step[0])
        return order


def load_machine(raw):
    """Validate ``raw`` and return a Machine, or raise FSMError."""
    report = validate_machine(raw)
    if not report["valid"]:
        errors = report["errors"]
        extra = f" (+{len(errors) - 1} more)" if len(errors) > 1 else ""
        raise FSMError(f"Invalid machine: {errors[0]}{extra}", errors)
    return Machine(raw)


def build_machine(mtype, name, inputs, outputs, states, initial, transitions):
    """Assemble a shared-format dictionary.

    ``states``: list of (id, name, output_or_None). ``transitions``: list of
    (from, input, to, output_or_None).
    """
    out_states = []
    for sid, sname, sout in states:
        state = {"id": sid, "name": sname}
        if mtype == MOORE:
            state["output"] = sout
        out_states.append(state)
    out_trans = []
    for frm, inp, to, out in transitions:
        t = {"from": frm, "input": inp, "to": to}
        if mtype == MEALY:
            t["output"] = out
        out_trans.append(t)
    return {
        "version": 1,
        "name": name,
        "type": mtype,
        "inputs": list(inputs),
        "outputs": list(outputs),
        "states": out_states,
        "initial_state": initial,
        "transitions": out_trans,
    }


def clone(raw):
    return copy.deepcopy(raw)
