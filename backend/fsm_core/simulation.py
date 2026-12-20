"""Simulation using the shared output convention."""

from ._model import load_machine
from .errors import FSMError


def simulate_machine(machine, inputs):
    """Run ``inputs`` (a list of input symbols) from the initial state.

    Returns::

        {"states": [n + 1 state ids], "initial_output": str | None,
         "outputs": [n outputs], "final_state": str}

    Mealy: ``initial_output`` is None; each input yields its transition output.
    Moore: ``initial_output`` is the initial state's output; each input yields
    the destination state's output.

    Raises FSMError for an invalid machine, an unknown input symbol, or a
    missing transition (incomplete machine).
    """
    m = load_machine(machine)
    if not isinstance(inputs, (list, tuple)):
        raise FSMError("'inputs' must be a list of input symbols.")
    state = m.initial
    path, outputs = [state], []
    for step, symbol in enumerate(inputs, 1):
        if not isinstance(symbol, str) or symbol not in m.inputs:
            raise FSMError(f"Input #{step} {symbol!r} is not in the machine's input alphabet.")
        result = m.observe(state, symbol)
        if result is None:
            raise FSMError(
                f"No transition from state '{state}' on input '{symbol}' (step {step}); "
                "the machine is incomplete."
            )
        state, out = result
        path.append(state)
        outputs.append(out)
    return {
        "states": path,
        "initial_output": m.initial_output,
        "outputs": outputs,
        "final_state": state,
    }
