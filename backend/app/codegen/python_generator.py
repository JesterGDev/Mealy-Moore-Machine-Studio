"""Python code generator for Mealy/Moore machines.

Generates a standalone Python module with the same observable behavior as the
reference simulator and the same symbol mapping order as the JSON.
"""
from __future__ import annotations

from typing import Any

from app.fsm_core import FSMError, validate_machine


def _sanitize_name(name: str | None) -> str:
    base = (name or "fsm").strip().lower()
    out = []
    for ch in base:
        out.append(ch if ch.isalnum() else "_")
    s = "".join(out).strip("_")
    while "__" in s:
        s = s.replace("__", "_")
    return s or "fsm"


def _py_str(s: str) -> str:
    return repr(s)


def generate_python(machine: dict[str, Any]) -> dict[str, Any]:
    """Generate a standalone Python FSM module.

    Returns ``{"code": str, "filename": str, "warnings": list[str]}``.
    """
    report = validate_machine(machine)
    if not report["valid"]:
        errors = report["errors"]
        extra = f" (+{len(errors) - 1} more)" if len(errors) > 1 else ""
        raise FSMError(f"Invalid machine: {errors[0]}{extra}", errors)

    m = machine
    name = m.get("name") or "fsm"
    slug = _sanitize_name(name)
    mtype = m["type"]
    inputs = list(m["inputs"])
    outputs = list(m["outputs"])
    states = list(m["states"])
    state_ids = [s["id"] for s in states]
    initial = m["initial_state"]

    # transitions
    tmap: dict[tuple[str, str], tuple[str, str | None]] = {}
    for t in m["transitions"]:
        tmap[(t["from"], t["input"])] = (t["to"], t.get("output"))

    lines: list[str] = []
    w = lines.append
    w(f'"""Generated FSM module: {name} ({mtype})."""')
    w("from __future__ import annotations")
    w("")
    w(f"MACHINE_NAME = {_py_str(name)}")
    w(f"MACHINE_TYPE = {_py_str(mtype)}")
    w(f"INPUTS = {inputs!r}")
    w(f"OUTPUTS = {outputs!r}")
    w(f"STATES = {state_ids!r}")
    w(f"INITIAL_STATE = {_py_str(initial)}")
    if mtype == "moore":
        state_out = {s["id"]: s["output"] for s in states}
        w(f"STATE_OUTPUTS = {state_out!r}")
    else:
        w("STATE_OUTPUTS = {}")
    w("")
    w("# (from_state, input) -> (to_state, output_or_None)")
    w("TRANSITIONS = {")
    for sid in state_ids:
        for inp in inputs:
            entry = tmap.get((sid, inp))
            if entry is None:
                continue
            to, out = entry
            w(f"    ({_py_str(sid)}, {_py_str(inp)}): ({_py_str(to)}, {_py_str(out) if out is not None else 'None'}),")
    w("}")
    w("")
    w("")
    w("class FSM:")
    w("    def __init__(self):")
    w("        self.reset()")
    w("")
    w("    def reset(self):")
    w("        self.state = INITIAL_STATE")
    w("        return self.state")
    w("")
    w("    def current_output(self):")
    w("        if MACHINE_TYPE == 'moore':")
    w("            return STATE_OUTPUTS[self.state]")
    w("        return None")
    w("")
    w("    def step(self, symbol):")
    w("        key = (self.state, symbol)")
    w("        if key not in TRANSITIONS:")
    w("            raise ValueError(f'No transition from {self.state!r} on input {symbol!r}')")
    w("        to, out = TRANSITIONS[key]")
    w("        self.state = to")
    w("        if MACHINE_TYPE == 'moore':")
    w("            return STATE_OUTPUTS[to]")
    w("        return out")
    w("")
    w("    def simulate(self, inputs):")
    w("        self.reset()")
    w("        states = [self.state]")
    w("        outputs = []")
    w("        for sym in inputs:")
    w("            out = self.step(sym)")
    w("            states.append(self.state)")
    w("            outputs.append(out)")
    w("        return {")
    w("            'states': states,")
    w("            'initial_output': (STATE_OUTPUTS[INITIAL_STATE] if MACHINE_TYPE == 'moore' else None),")
    w("            'outputs': outputs,")
    w("            'final_state': self.state,")
    w("        }")
    w("")
    w("")
    w("if __name__ == '__main__':")
    w("    import json, sys")
    w("    data = sys.stdin.read().strip()")
    w("    if not data:")
    w("        sys.exit(0)")
    w("    req = json.loads(data)")
    w("    inputs = req.get('inputs', [])")
    w("    fsm = FSM()")
    w("    res = fsm.simulate(inputs)")
    w("    print(json.dumps(res))")

    code = "\n".join(lines) + "\n"
    return {"code": code, "filename": f"{slug}.py", "warnings": []}
