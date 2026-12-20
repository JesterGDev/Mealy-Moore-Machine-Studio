# fsm_core

FSM algorithms for Mealy/Moore Machine Studio (owner: Minahil Saeed, branch `feature/fsm-core`, located at `backend/app/fsm_core/`).
Pure Python 3, no third-party dependencies (tests use `pytest`).

All functions take machine dictionaries in the shared JSON format and are
imported from the package root:

```python
from app.fsm_core import (validate_machine, simulate_machine, minimize_machine,
                          convert_machine, compose_machines, get_test_helpers, FSMError)
```

Run from the `backend/` folder (or put `backend/` on `PYTHONPATH`). Inside the package all imports are relative, so it also works if the folder is renamed.

## Error handling

`validate_machine` never raises; it returns a report. Every other function
raises `FSMError` (a `ValueError`) when it cannot proceed. `err.message` is one
readable sentence; `err.errors` lists every problem. The API layer should catch
`FSMError` and return `err.message` / `err.errors`.

## Public functions

| Function | Returns |
|---|---|
| `validate_machine(machine)` | `{"valid", "errors", "warnings", "deterministic", "complete", "missing_transitions"}` |
| `simulate_machine(machine, inputs)` | `{"states", "initial_output", "outputs", "final_state"}` |
| `minimize_machine(machine)` | `{"machine", "original_state_count", "minimized_state_count", "removed_unreachable", "merged_states"}` |
| `convert_machine(machine, target_type, initial_output=None)` | converted machine dict |
| `compose_machines(machine_a, machine_b)` | composed machine dict |
| `get_test_helpers(machine)` | W/Wp helper data (see below) |

### validate_machine
Errors (machine unusable): missing fields, bad type, unknown states/inputs/outputs,
bad initial state, Mealy transition or Moore state without output, duplicate ids/symbols,
**nondeterminism** (two transitions with the same from/input).
Warnings (still usable): **incompleteness** (missing transitions are listed in
`missing_transitions`, never added), unreachable states, unused outputs, symbols with
spaces, ignored fields.

### simulate_machine
Follows the agreed convention. Mealy: `initial_output` is `null`, n inputs give n outputs.
Moore: `initial_output` is the initial state's output; each input gives the destination
state's output. `states` has n + 1 entries. Raises `FSMError` on an unknown input symbol or
a missing transition.

```python
simulate_machine(vending, ["coin", "select"])
# {"states": ["S0","S1","S0"], "initial_output": None,
#  "outputs": ["ready","dispense"], "final_state": "S0"}
simulate_machine(moore, ["start", "stop"])
# {"states": ["S0","S1","S0"], "initial_output": "idle",
#  "outputs": ["running","idle"], "final_state": "S0"}
```

### minimize_machine
Removes unreachable states, then partition refinement (Moore starts from state outputs).
The representative of a merged group keeps its id and name; the initial state's id is kept.
A missing transition counts as observable behavior, so incomplete machines are minimized
without adding transitions. State counts: `original_state_count` counts all input states.

### convert_machine
Observable behavior (the `outputs` list) is preserved for every input sequence.
- **Mealy -> Moore**: states become (state, output-on-entry) pairs, reachable part only,
  ids `S0, S1, ...`. A Moore machine has an output before any input, a Mealy machine does
  not, so the initial state gets a placeholder `initial_output` (default: first declared output).
- **Moore -> Mealy**: each transition outputs its destination state's output; the initial
  state's output is dropped.
- Same type: returns a copy.

### compose_machines
Synchronous product: both machines get every input. Composite output is `"<outA>|<outB>"`
(Mealy per transition, Moore per state). Compatible = both valid, same type, same input
alphabet; otherwise `FSMError` lists every incompatibility. Only reachable pairs are built.
Composite state ids are `S0, S1, ...` (names `"A x B"`).
> The project text only says "parallel/synchronous composition", so this definition is my
> reading of it. Confirm with the course requirements.

### get_test_helpers (for Talha's W/Wp, proposed, needs his confirmation)
Requires a valid machine that is complete and minimal over its reachable states, otherwise
`FSMError` says what to fix (e.g. "call minimize_machine first").
Returns `states`, `unreachable_states`, `state_cover` (shortest access sequence per state),
`transition_cover` (`[]` plus `state_cover[s] + [i]`), `characterization_set` (W) and
`identification_sets` (per-state subset of W for Wp). Sequences are lists of input symbols.
For Moore machines `[]` can distinguish states by output alone (observed as the last output
of the access sequence).

## Sample files and checking examples

`samples/vending_mealy.json`, `samples/simple_moore.json` (from the shared schema document).

Validate a folder of machines (for Qadeer's controller examples):

```
cd backend
python -m app.fsm_core.validate_examples ../examples
```

Scans the folder **recursively** (so `mealy/` and `moore/` subfolders are included) and skips
`*.traces.json` files, which hold expected traces rather than machines. Prints errors/warnings
and state counts before/after minimization per file; exit code 1 if any file is invalid.

## Tests

```
cd backend
python -m pytest app/fsm_core -q
```
Result: **41 passed**. Covers valid samples, every validation error class, both output
conventions, incomplete machines, and randomized equivalence checks (all input sequences up
to length 6) for minimization, both conversion directions, composition, and distinguishing
coverage of the W/Wp helpers.

## Known limitations

- Composition is defined as above (same type, same inputs, `|`-joined outputs); different
  types or alphabets are rejected rather than adapted.
- Conversion Mealy -> Moore needs a placeholder initial output; Moore -> Mealy loses it, so a
  Moore -> Mealy -> Moore round trip may change `initial_output`.
- Nondeterministic machines are rejected, not determinized.
- Functions are not thread-shared state; they are pure and do not mutate their inputs.
- The six controller examples are not in this repo yet; run `validate_examples` on them when
  Qadeer's files land in `examples/`.