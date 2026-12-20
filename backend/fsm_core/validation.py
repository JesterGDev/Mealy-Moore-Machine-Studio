"""Machine validation: structure, determinism, completeness."""

MEALY = "mealy"
MOORE = "moore"
MACHINE_TYPES = (MEALY, MOORE)
SUPPORTED_VERSION = 1
REQUIRED_FIELDS = ("type", "inputs", "outputs", "states", "initial_state", "transitions")


def validate_machine(machine):
    """Check a machine dictionary against the shared JSON format.

    Never raises for bad machine content. Returns::

        {
          "valid": bool,                  # True when there are no errors
          "errors": [str, ...],           # problems that make the machine unusable
          "warnings": [str, ...],         # usable, but worth fixing
          "deterministic": bool,          # no duplicate (state, input) transitions
          "complete": bool,               # every (state, input) has a transition
          "missing_transitions": [{"from": str, "input": str}, ...]
        }

    Nondeterminism is an error. Incompleteness is a warning (the machine can
    still be simulated and minimized); missing transitions are listed, never
    added.
    """
    errors, warnings = [], []
    if not isinstance(machine, dict):
        return _report(["Machine must be a JSON object."], [], True, False, [])

    for field in REQUIRED_FIELDS:
        if field not in machine:
            errors.append(f"Missing required field '{field}'.")

    mtype = machine.get("type")
    if "type" in machine and mtype not in MACHINE_TYPES:
        errors.append(f"Field 'type' must be 'mealy' or 'moore', got {mtype!r}.")
        mtype = None
    version = machine.get("version")
    if version is not None and version != SUPPORTED_VERSION:
        warnings.append(f"Unsupported 'version' {version!r}; expected {SUPPORTED_VERSION}.")

    inputs = _symbols(machine, "inputs", errors, warnings)
    outputs = _symbols(machine, "outputs", errors, warnings)
    state_ids, state_outputs = _states(machine, mtype, outputs, errors, warnings)

    initial = machine.get("initial_state")
    if "initial_state" in machine and (not isinstance(initial, str) or initial not in state_ids):
        errors.append(f"initial_state {initial!r} does not match any state id.")
        initial = None

    delta, used_outputs, deterministic = _transitions(
        machine, mtype, inputs, outputs, state_ids, errors, warnings
    )

    missing = [
        {"from": s, "input": i} for s in state_ids for i in inputs if (s, i) not in delta
    ]
    by_state = {}
    for item in missing:
        by_state.setdefault(item["from"], []).append(item["input"])
    for s, ins in by_state.items():
        warnings.append(
            f"Incomplete: state '{s}' has no transition for input(s): {', '.join(ins)}."
        )

    if initial is not None:
        seen, stack = {initial}, [initial]
        while stack:
            cur = stack.pop()
            for i in inputs:
                if (cur, i) in delta and delta[(cur, i)] not in seen:
                    seen.add(delta[(cur, i)])
                    stack.append(delta[(cur, i)])
        for s in state_ids:
            if s not in seen:
                warnings.append(f"State '{s}' is unreachable from the initial state.")

    used = used_outputs | set(state_outputs.values())
    for o in outputs:
        if o not in used:
            warnings.append(f"Output '{o}' is declared but never used.")

    return _report(errors, warnings, deterministic, not missing and bool(state_ids), missing)


def _report(errors, warnings, deterministic, complete, missing):
    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "deterministic": deterministic,
        "complete": complete and not errors,
        "missing_transitions": missing,
    }


def _symbols(machine, key, errors, warnings):
    if key not in machine:
        return []
    value = machine[key]
    if not isinstance(value, list):
        errors.append(f"'{key}' must be a list of symbols.")
        return []
    if not value:
        errors.append(f"'{key}' must contain at least one symbol.")
    valid, seen = [], set()
    for sym in value:
        if not isinstance(sym, str) or not sym:
            errors.append(f"'{key}' contains invalid symbol {sym!r}; symbols must be non-empty strings.")
        elif sym in seen:
            errors.append(f"Duplicate symbol '{sym}' in '{key}'.")
        else:
            seen.add(sym)
            valid.append(sym)
            if any(c.isspace() for c in sym):
                warnings.append(f"Symbol '{sym}' in '{key}' contains spaces; use names like button_press.")
    return valid


def _states(machine, mtype, outputs, errors, warnings):
    ids, state_outputs = [], {}
    if "states" not in machine:
        return ids, state_outputs
    raw = machine["states"]
    if not isinstance(raw, list):
        errors.append("'states' must be a list.")
        return ids, state_outputs
    if not raw:
        errors.append("'states' must contain at least one state.")
    for k, state in enumerate(raw, 1):
        if not isinstance(state, dict):
            errors.append(f"State #{k} must be an object.")
            continue
        sid = state.get("id")
        if not isinstance(sid, str) or not sid:
            errors.append(f"State #{k} must have a non-empty string 'id'.")
            continue
        if sid in ids:
            errors.append(f"Duplicate state id '{sid}'.")
            continue
        ids.append(sid)
        if "name" in state and not isinstance(state["name"], str):
            warnings.append(f"State '{sid}' has a non-string 'name'.")
        out = state.get("output")
        if mtype == MOORE:
            if out is None:
                errors.append(f"Moore state '{sid}' has no output.")
            elif not isinstance(out, str) or out not in outputs:
                errors.append(f"State '{sid}' uses output {out!r} which is not in 'outputs'.")
            else:
                state_outputs[sid] = out
        elif mtype == MEALY and "output" in state:
            warnings.append(f"Mealy state '{sid}' has an 'output' field; it is ignored.")
    return ids, state_outputs


def _transitions(machine, mtype, inputs, outputs, state_ids, errors, warnings):
    """Return ({(from, input): to}, used transition outputs, deterministic)."""
    delta, used, first_seen, deterministic = {}, set(), {}, True
    if "transitions" not in machine:
        return delta, used, deterministic
    raw = machine["transitions"]
    if not isinstance(raw, list):
        errors.append("'transitions' must be a list.")
        return delta, used, deterministic
    for k, t in enumerate(raw, 1):
        if not isinstance(t, dict):
            errors.append(f"Transition #{k} must be an object.")
            continue
        frm, inp, to = t.get("from"), t.get("input"), t.get("to")
        label = f"Transition #{k} ({frm} --{inp}--> {to})"
        ok = True
        for field, val in (("from", frm), ("to", to)):
            if not isinstance(val, str) or val not in state_ids:
                errors.append(f"{label}: '{field}' {val!r} is not a known state id.")
                ok = False
        if not isinstance(inp, str) or inp not in inputs:
            errors.append(f"{label}: input {inp!r} is not in 'inputs'.")
            ok = False
        out = t.get("output")
        if mtype == MEALY:
            if out is None:
                errors.append(f"{label}: Mealy transition has no output.")
            elif not isinstance(out, str) or out not in outputs:
                errors.append(f"{label}: output {out!r} is not in 'outputs'.")
            else:
                used.add(out)
        elif mtype == MOORE and "output" in t:
            warnings.append(f"{label}: Moore transitions have no output; the field is ignored.")
        if not ok:
            continue
        key = (frm, inp)
        if key in first_seen:
            deterministic = False
            errors.append(
                f"Nondeterministic: state '{frm}' has more than one transition on input "
                f"'{inp}' (transitions #{first_seen[key]} and #{k})."
            )
        else:
            first_seen[key] = k
            delta[key] = to
    return delta, used, deterministic
