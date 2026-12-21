# Mealy/Moore Machine Studio: User Guide (DRAFT)

> **Draft status:** Sections marked **[TODO]** depend on the final UI and API and must be confirmed with the module owners before submission. Screenshots are placeholders until the application runs.

## 1. What is Mealy/Moore Machine Studio?

Mealy/Moore Machine Studio is a web application for designing finite-state machines (FSMs). You can draw a machine, check that it is valid, simulate input sequences, convert between Mealy and Moore form, minimize it, generate C and Python code, and test that generated code behaves like the original machine.

**Mealy vs Moore in one line:** in a Mealy machine the output is produced by a *transition*; in a Moore machine the output is produced by a *state*.

## 2. Requirements and starting the application

**[TODO: confirm exact commands with Dawar (backend) and Rubab (frontend)]**

- Python 3.11+, Node.js 18+, and GCC or Clang (for compiling generated C code).
- Start the backend (FastAPI), then the frontend (Vite), and open the address shown in the terminal.

*Screenshot placeholder: application home screen.*

## 3. Creating a machine

1. Choose the machine type: **Mealy** or **Moore**.
2. Add states. Give each state an id (for example `S0`) and a name.
3. Mark one state as the **initial state**.
4. Define the **input** and **output** alphabets.
5. Add transitions: pick the source state, the input symbol and the target state.
   - **Mealy:** also choose the output of the transition.
   - **Moore:** instead, choose the output of each *state*.

Rules: symbols have no spaces and are case-sensitive. Every state needs exactly one transition for every input (see section 5).

*Screenshot placeholder: editor canvas with a small machine.*

## 4. Saving and loading (JSON)

Machines are saved as JSON files and can be loaded again later. Ready-made machines are in the `examples/` folder (see `examples/README.md`).

A minimal Mealy machine:

```json
{
  "version": 1,
  "name": "Turnstile",
  "type": "mealy",
  "inputs": ["coin", "push"],
  "outputs": ["unlock", "blocked", "refund", "pass"],
  "states": [{"id": "S0", "name": "Locked"}, {"id": "S1", "name": "Unlocked"}],
  "initial_state": "S0",
  "transitions": [
    {"from": "S0", "input": "coin", "to": "S1", "output": "unlock"},
    {"from": "S0", "input": "push", "to": "S0", "output": "blocked"},
    {"from": "S1", "input": "coin", "to": "S1", "output": "refund"},
    {"from": "S1", "input": "push", "to": "S0", "output": "pass"}
  ]
}
```

For a Moore machine, each state has an `"output"` field and transitions have no `"output"`. The full format is in `docs/fsm-json-schema.md`.

## 5. Validating a machine

Validation checks that the machine is well formed:

- **Structure:** the initial state exists, and all transitions use known states, inputs and outputs.
- **Determinism:** no state has two transitions for the same input.
- **Completeness:** every state has a transition for every input.

Errors are reported instead of being silently fixed. Fix them in the editor and validate again.

**[TODO: describe the exact error messages and where they appear in the UI.]**

## 6. Simulating input sequences

Enter a sequence of inputs, for example `coin, push`, and run the simulation. The result lists the visited states and the outputs.

For *n* inputs:

- The list of states has *n* + 1 entries (it starts with the initial state).
- **Mealy:** `initial_output` is empty and there are *n* outputs (one per transition).
- **Moore:** `initial_output` is the output of the initial state, and there are *n* outputs (the output of each state reached).

Example (Turnstile, inputs `coin, push`): states `S0, S1, S0`, outputs `unlock, pass`.

You can compare simulator results with the expected traces in `examples/*/<name>.traces.json`.

*Screenshot placeholder: simulation result.*

## 7. Converting and minimizing

- **Mealy ↔ Moore conversion** produces an equivalent machine of the other type. Conversion usually changes the number of states.
- **Minimization** merges states that behave identically (partition refinement) and reports the number of states before and after.
- **Composition** combines two machines that run together.

**[TODO: confirm button names and result display with Minahil and Rubab.]**

*Screenshot placeholder: minimization result (original vs minimized states).*

## 8. Generating code

You can generate an implementation of the machine as:

- **C, switch-based:** the logic is written with `switch` statements.
- **C, table-based:** the logic is stored in a transition table.
- **Python.**

The generated code starts in the initial state and steps once per input.

**[TODO: confirm output file names and how to download the code with Dawar.]**

## 9. Testing an implementation

The studio generates test suites and runs them against the generated code:

- **W-method** and **Wp-method:** systematic test suites. They take an extra-state bound *k* (the number of extra states the implementation may have compared with the specification).
- **Random testing:** random input sequences from a fixed seed, so results are repeatable.
- **Mutants:** deliberately faulty versions of a machine (50 in total over the six controllers). The number of mutants a suite detects measures how good the suite is.

Each test is run from the initial state (the implementation is reset before every test).

**[TODO: describe how to start a test run and read the results; add the numbers from the evaluation tables.]**

## 10. Example controllers

Six controllers are provided (3 Mealy, 3 Moore): Turnstile, Sequence Detector 101, Coffee Machine, Traffic Light, Automatic Door Controller and Keypad Lock. See `docs/controller_examples.md` for diagrams, tables and expected traces.

## 11. Troubleshooting

| Problem | What to check |
|---|---|
| Validation says a transition is missing | The machine is not complete: add a transition for every state and input. |
| Validation says a transition is duplicated | Two transitions have the same source state and input. Remove one. |
| The file will not load | Check the JSON syntax (missing comma or bracket) and that `"version": 1` is present. |
| C code does not compile or run | Check that GCC or Clang is installed and on your PATH. |

**[TODO: add real error messages once the application is running.]**
