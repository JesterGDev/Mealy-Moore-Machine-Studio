# Examples

Example finite-state machines in the shared FSM JSON v1 format (see `docs/fsm-json-schema.md`). They are used to test the editor, validator, simulator, minimizer, code generators and conformance tests.

Owner: Qadeer. Full descriptions, state diagrams, transition tables and traces are in [`docs/controller_examples.md`](../docs/controller_examples.md).

## Folder layout

```
examples/
├── mealy/   # Mealy machines (outputs on transitions)
└── moore/   # Moore machines (outputs on states)
```

Each controller has two files:

- `<name>.json`: the machine itself.
- `<name>.traces.json`: three expected input/output traces (`T001` to `T003`) for checking the simulator and generated code.

## Controller examples

| # | Controller | Type | States | Transitions | Machine file |
|---|---|---|---|---|---|
| 1 | Turnstile | Mealy | 2 | 4 | `mealy/turnstile.json` |
| 2 | Sequence Detector 101 | Mealy | 3 | 6 | `mealy/sequence_detector_101.json` |
| 3 | Coffee Machine | Mealy | 3 | 9 | `mealy/coffee_machine.json` |
| 4 | Traffic Light | Moore | 3 | 6 | `moore/traffic_light.json` |
| 5 | Automatic Door Controller | Moore | 4 | 12 | `moore/door_controller.json` |
| 6 | Keypad Lock (code 1-2) | Moore | 3 | 6 | `moore/keypad_lock.json` |

`mealy/simple_vending_machine.json` and `moore/simple_moore_example.json` are the original starter examples and are not part of the six controllers.

## Rules every example follows

- Complete: every state has exactly one transition for every input.
- Deterministic: no state has two transitions for the same input.
- Mealy machines put `output` on transitions. Moore machines put `output` on states and omit it from transitions.
- Symbols (inputs, outputs, state ids) have no spaces and are case-sensitive.

## Trace file format

```json
{
  "machine": "Turnstile",
  "type": "mealy",
  "tests": [
    {
      "id": "T001",
      "inputs": ["coin", "push"],
      "expected": { "initial_output": null, "outputs": ["unlock", "pass"] }
    }
  ]
}
```

For Mealy machines `initial_output` is `null` and `outputs` has one entry per input. For Moore machines `initial_output` is the output of the initial state and `outputs` has one entry per input (the output of each state reached).
