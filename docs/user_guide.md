# Mealy/Moore Machine Studio: User Guide

> **Status:** The text below was checked against the application code on `main`. Screenshots in this guide were taken from the running application and are stored in `docs/screenshots/`.

## 1. What is Mealy/Moore Machine Studio?

Mealy/Moore Machine Studio is a web application for designing finite-state machines (FSMs). You can draw a machine, check that it is valid, simulate input sequences, convert between Mealy and Moore form, minimize it, combine two machines, generate C and Python code, and test that the generated code behaves like the original machine.

**Mealy vs Moore in one line:** in a Mealy machine the output is produced by a *transition*; in a Moore machine the output is produced by a *state*.

The application has two parts: a Python backend (FastAPI) that does the work, and a React frontend that you use in the browser. Both must be running.

## 2. Requirements and starting the application

You need:

- Python 3.11 or newer
- Node.js 18 or newer
- GCC or Clang, only if you want to run tests on generated **C** code (Python and Reference targets do not need it)

### Start the backend (first terminal)

Windows (Command Prompt):

```
cd backend
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
set PYTHONPATH=.
python -m uvicorn app.main:app --reload --port 8000
```

macOS / Linux:

```
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

Check that it works by opening `http://127.0.0.1:8000/api/health` in the browser. It should answer with `"status": "ok"`.

### Start the frontend (second terminal)

```
cd frontend
npm install
npm run dev
```

Open the address shown in the terminal, normally `http://localhost:5173`. The frontend sends its requests to the backend on port 8000 automatically, so the backend must stay running.

![Application home screen with a machine loaded](screenshots/01_mealy_editor.png)

*Figure 1: The application with a machine loaded.*

## 3. The screen

The window has a header and three columns:

- **Header:** `New`, `Open JSON`, `Save JSON`, and the title of the application.
- **Left column (editor):** the machine's settings: *Machine* (type and initial state), *Inputs*, *Outputs*, *States* and *Transitions*.
- **Middle (canvas):** the machine drawn as a graph. States can be dragged to new positions.
- **Right column (operations):** *Check and simulate*, *Transform*, *Code generation* and *Conformance testing*, with the results shown below them.

When the application starts it shows a small example machine (a Mealy "Simple Vending Machine").

## 4. Creating a machine

1. Click **New** to start an empty machine, then choose its **Type** (Mealy or Moore) in the *Machine* section.
2. Add **Inputs** and **Outputs**: type a symbol into the *new symbol* box and click **Add**. Spaces in a symbol are replaced by `_`. Click a symbol (it shows `×`) to remove it.
3. Click **Add state** for each state. Every state has an id (`S0`, `S1`, ...) and a name. For a **Moore** machine, also choose the state's output.
4. Choose the **Initial** state in the *Machine* section.
5. Add transitions in either of two ways:
   - Click **Add transition** in the *Transitions* section and choose the source state, input and target state. For a **Mealy** machine also choose the transition's output.
   - Drag a line from one state to another on the canvas. The new transition uses the first input that the source state has no transition for yet.
6. Use `×` next to a state or transition to delete it.

Rules: symbols are case-sensitive and have no spaces. Every state needs exactly one transition for every input (see section 6).

![Mealy machine (Turnstile) in the editor](screenshots/01_mealy_editor.png)

*Figure 2: A Mealy machine (Turnstile). Outputs are on the transitions.*

![Moore machine (Traffic Light) in the editor](screenshots/02_moore_editor.png)

*Figure 3: A Moore machine (Traffic Light). Outputs are shown inside the states.*

## 5. Saving and loading (JSON)

- **Save JSON** downloads the machine as a `.json` file. The file name comes from the machine's name (for example `turnstile.json`).
- **Open JSON** loads a machine from a file. If the file is not a machine in the shared format the header shows *"Could not open <file>: This file is not a machine in the shared format."*

Ready-made machines are in the `examples/` folder (see `examples/README.md`). A minimal Mealy machine looks like this:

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

For a Moore machine each state has an `"output"` field and transitions have no `"output"`. The full format is in `docs/fsm-json-schema.md`.

## 6. Validating a machine

Click **Validate** (*Check and simulate*). The result starts with a summary such as **Valid · deterministic · complete**, followed by errors (red) and warnings (orange).

- **Errors** make the machine unusable. Examples: an initial state that does not exist, a transition without an output (Mealy), a state without an output (Moore), or **nondeterminism**.
- **Warnings** do not block you. The most important one is **incompleteness**: a state with no transition for some input. The machine is still *Valid*, but the summary says *incomplete*. Unreachable states and unused outputs are also reported as warnings.

Typical messages:

| Message | Meaning and fix |
|---|---|
| `Nondeterministic: state 'S0' has more than one transition on input 'coin' ...` | Two transitions have the same source state and input. Delete one. |
| `initial_state 'S9' does not match any state id.` | Choose an existing state as the **Initial** state. |
| `Incomplete: state 'S1' has no transition for input(s): push.` | Add a transition for that state and input. Required before generating W/Wp tests. |
| `Output 'pass' is declared but never used.` | Warning only. Remove the output or use it. |

![Validation error for a nondeterministic machine](screenshots/03_validation_error.png)

*Figure 4: Validation reports a nondeterministic transition.*

## 7. Simulating input sequences

Type inputs into the box in *Check and simulate*, separated by spaces or commas (for example `coin push`), and click **Simulate**. The result shows the initial output (Moore only), a table with the **Input**, the **State reached** and the **Output** of every step, and the **Final state**.

For *n* inputs:

- **Mealy:** there is no initial output and there are *n* outputs, one per transition.
- **Moore:** the initial output is the output of the initial state, and there are *n* outputs, the output of each state reached.

Example (Turnstile, inputs `coin push`): outputs `unlock`, `pass`. If an input is not in the machine's alphabet the result shows an error such as *Input #2 'kick' is not in the machine's input alphabet.* You can compare simulation results with the expected traces in `examples/*/<name>.traces.json`.

![Simulation result for the input coin push](screenshots/04_simulation.png)

*Figure 5: Simulation of the Turnstile with the inputs `coin push`.*

## 8. Transform: minimize, convert, compose

All three are in the *Transform* section. After each one, click **Open in editor** to load the resulting machine; you can then save it.

- **Minimize** merges states that behave identically and shows *States: before → after*. Unreachable states are removed first. A machine that is already minimal shows the same number twice (all six controller examples are already minimal).
- **Convert to Moore / Convert to Mealy** produces an equivalent machine of the other type (the button shows the opposite of the current type). Mealy to Moore usually needs more states, because each state is split by the output it is entered with. Moore to Mealy keeps the number of states. A Moore machine has an output before any input and a Mealy machine does not, so the Mealy-to-Moore result uses a placeholder initial output (the first declared output).
- **Compose with file…** combines the current machine with a second machine you choose from a `.json` file. Both machines receive every input at the same time, and each output is written as `<outputA>|<outputB>`. The two machines must be valid, of the same type and have the same input alphabet, otherwise the result lists every incompatibility.

![Minimization result](screenshots/05_minimize.png)

*Figure 6: Minimization result (States: 2 → 2).*

## 9. Generating code

In *Code generation* choose a language and click **Generate**:

- **C** with style **switch** (logic written with `switch` statements) or **table** (logic stored in a transition table). Files: `<name>_switch.c` or `<name>_table.c`.
- **Python**. File: `<name>.py`.

The generated code is shown on the page, and **Download <file>** saves it. The generated C file includes a small test program so it can be compiled and run on its own.

![Generated C code](screenshots/06_generated_c.png)

*Figure 7: Generated C code with the download button.*

## 10. Testing an implementation

The *Conformance testing* section creates test suites and runs them against the machine or its generated code. It works in two steps.

**Step 1: generate tests.** Choose a method and click **Generate tests**:

- **W-method** and **Wp-method:** systematic test suites. They have one setting, **Extra states**, the number of extra states the implementation may have compared with the specification (the bound *k*; start with 0 or 1). The machine must be valid, complete and minimal; otherwise a message tells you what to fix (for example, run **Minimize** first).
- **Random:** random input sequences with the settings **Tests** (default 20), **Max length** (default 10) and **Seed** (default 42). The same seed always gives the same tests.

The result lists the number of tests and every test as `T001: inputs → expected outputs`.

**Step 2: run tests.** Choose a target and click **Run tests** (it stays disabled until tests exist, and tests become invalid when you change the machine):

| Target | What is tested |
|---|---|
| Reference | The reference simulator |
| Python | The generated Python code |
| C switch / C table | The generated C code, compiled with GCC or Clang |

The result shows **N passed, M failed** and a table with *Test*, *Result* (pass or fail) and *Details* for each test. Each test starts from the initial state.

For the measured effectiveness of these suites on mutants (faulty versions of the six controllers) see `docs/evaluation.md`. In short, W and Wp found 47 of 50 mutants at k = 0 and all 50 at k = 1.

![Conformance test result](screenshots/07_conformance.png)

*Figure 8: Generated Wp tests and their result.*

## 11. Example controllers

Six controllers are provided (3 Mealy, 3 Moore): Turnstile, Sequence Detector 101, Coffee Machine, Traffic Light, Automatic Door Controller and Keypad Lock. Load any of them with **Open JSON**. See `docs/controller_examples.md` for diagrams, tables and expected traces.

## 12. Troubleshooting

| Problem | What to check |
|---|---|
| Buttons show an error like "Failed to fetch" or nothing happens | The backend is not running. Start it (section 2) and keep its terminal open. |
| *Could not open ...: This file is not a machine in the shared format.* | The file is not a machine JSON. Check the file and that it has `type`, `inputs`, `outputs`, `states` and `transitions`. |
| Validation says a state is incomplete | Add the missing transition. Complete machines are needed for W/Wp tests. |
| Validation says nondeterministic | Remove the duplicate transition (same source state and input). |
| Generate tests refuses the machine | The machine must be complete and minimal. Fix validation warnings and click **Minimize**. |
| **Run tests** is disabled | Click **Generate tests** first, and do it again after changing the machine. |
| C targets fail or report a compiler error | Install GCC or Clang and make sure it is on your PATH. Python and Reference targets work without it. |
| `pip.exe` or `uvicorn.exe` is blocked on Windows | Run them through Python instead: `python -m pip ...` and `python -m uvicorn ...`. |
| `node` or `git` is "not recognized" after installing | Close the terminal (or VS Code) and open a new one. |
