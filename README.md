# Mealy/Moore Machine Studio

A visual Mealy and Moore finite-state machine design studio with simulation, minimization, code generation, and conformance testing.

---

## 1. Project Overview

**Mealy/Moore Machine Studio** is a university Theory of Automata project built as a modular web application. Users can visually design Mealy and Moore finite-state machines (FSMs), validate their formal properties, simulate input sequences, convert between Mealy and Moore representations, minimize states via partition refinement, compose compatible machines, generate executable C and Python code, and verify generated implementations using formal conformance testing (W-method, Wp-method, seeded random testing) and mutation analysis across 50 distinct mutants.

- **Submission Deadline:** 30 December 2026
- **Planning Document:** [Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx](Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx)
- **User Guide:** [docs/user_guide.md](docs/user_guide.md)
- **Controller Examples:** [docs/controller_examples.md](docs/controller_examples.md)
- **Measured Evaluation Results:** [docs/evaluation.md](docs/evaluation.md)

---

## 2. Problem Statement and Purpose

In Theory of Automata and embedded systems courses, students often study Mealy/Moore models, partition-refinement minimization, Mealy/Moore equivalence conversions, and conformance testing (such as W-method and Wp-method) purely on paper. Bridging the gap between formal state machines and reliable embedded/software implementations requires:

1. Making the behavioral difference between **Mealy** (output on transitions) and **Moore** (output on states) concrete and testable.
2. Enforcing formal properties (determinism, completeness, structural validity) rather than silently hiding errors.
3. Generating clean, deterministic C (switch-based and table-based, suitable for desktop testing and embedded wrappers) and Python code directly from verified FSM specifications.
4. Evaluating conformance test suites (W-method, Wp-method, and seeded random testing) against intentionally faulty implementations (**mutants**) to measure fault detection.

---

## 3. Feature Status

| Category | Feature | Status |
| --- | --- | --- |
| **Graphical Editor** | Visual React Flow canvas, state/transition editing, Mealy/Moore output modes, save/load JSON | **Implemented** |
| **FSM Validation** | Structural validation, determinism check, completeness check (with warnings/errors) | **Implemented** |
| **FSM Simulation** | Input-sequence simulation following the shared Mealy/Moore output convention | **Implemented** |
| **FSM Transformations** | Mealy ↔ Moore conversion, partition-refinement minimization, synchronous composition | **Implemented** |
| **Code Generation** | C switch-based generator, C table-based generator, standalone Python generator | **Implemented** |
| **C/Python Runtime** | Desktop GCC/Clang compile & run harness + Python runner with per-test reset | **Implemented** |
| **Conformance & Mutation** | W-method, Wp-method, seeded random suites, and 50 distinct mutants (`M001`–`M050`) | **Implemented** |
| **Examples & Evaluation** | Six controller examples (3 Mealy, 3 Moore), 18 expected traces, measured evaluation tables | **Implemented** |
| **UI Screenshots** | Capturing browser UI screenshots for `docs/user_guide.md` & `docs/evaluation.md` (§7) | **Pending manual capture** |
| **Stretch Goals** | L* learning for Mealy machines, hierarchical statecharts, Arduino/Wokwi wrapper | **Not implemented (Stretch)** |

---

## 4. Technology Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| **Frontend** | React 18, TypeScript, Vite 6, React Flow (`@xyflow/react`) | Graphical FSM editor, canvas, and operation panel |
| **Backend API** | Python 3.11+, FastAPI, Uvicorn, Pydantic | HTTP REST API and request validation |
| **Core Algorithms** | Python (`backend/app/fsm_core/`) | FSM validation, simulation, conversion, minimization, composition, W/Wp helpers |
| **Code Generation** | Python → C & Python (`backend/app/codegen/`) | Switch-based C, table-based C, and Python code generators |
| **Conformance & Runtime** | Python, GCC/Clang (`backend/app/conformance/`, `backend/app/runtime/`) | W/Wp/random test generation, 50-mutant evaluation, C/Python execution |
| **Data Exchange** | JSON | Shared FSM schema and API payloads |
| **Testing** | pytest (backend), `tsc --noEmit && vite build` (frontend) | Automated unit, integration, and build checks |

---

## 5. System Architecture

The frontend and backend remain strictly separated and communicate over HTTP JSON APIs:

```text
+-----------------------------------+        HTTP / JSON        +-----------------------------------+
|      Frontend (React + Vite)      | <-----------------------> |     Backend API (FastAPI)         |
|  - React Flow graphical editor    |   Vite /api -> :8000      |  - /api/health                    |
|  - Save / Load FSM JSON           |                           |  - /api/machines/*                |
|  - Simulation / Codegen / Test UI |                           |  - /api/codegen                   |
+-----------------------------------+                           |  - /api/tests/*                   |
                                                                +-----------------+-----------------+
                                                                                  |
                                           +------------------+-------------------+-------------------+
                                           |                  |                   |                   |
                                           v                  v                   v                   v
                                    +------------+     +------------+     +---------------+    +-------------+
                                    |  fsm_core  |     |  codegen   |     |  conformance  |    |   runtime   |
                                    | (Minahil)  |     |  (Dawar)   |     |    (Talha)    |    |   (Dawar)   |
                                    +------------+     +------------+     +---------------+    +-------------+
```

- **Frontend** (`frontend/`) never re-implements FSM math; it edits the shared JSON model and calls the FastAPI backend.
- **Backend API** (`backend/app/api/`) validates HTTP payloads via Pydantic (`backend/app/models/`) and delegates to `fsm_core`, `codegen`, `conformance`, and `runtime`.
- **Desktop C Harness** (`backend/app/runtime/`) compiles generated C code locally with GCC/Clang for repeatable automated conformance testing without physical Arduino hardware.

---

## 6. Repository Structure

```text
Mealy-Moore-Machine-Studio/
│
├── Documentation/                 # Project planning & team plan (preserved)
│   └── Mealy_Moore_Machine_Studio_Team_Plan.docx
│
├── frontend/                      # React + TypeScript + Vite + React Flow UI (Rubab)
│   ├── src/
│   │   ├── components/            # Canvas.tsx, Editor.tsx, Operations.tsx
│   │   ├── services/              # api.ts (HTTP client), machine.ts (JSON helpers)
│   │   ├── types/                 # fsm.ts
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── styles.css
│   ├── package.json
│   ├── vite.config.ts
│   └── README.md
│
├── backend/                       # FastAPI backend & Python packages
│   ├── app/
│   │   ├── main.py                # FastAPI entrypoint & CORS
│   │   ├── api/                   # health.py, machines.py, codegen.py, tests.py
│   │   ├── models/                # Pydantic request/schema models
│   │   ├── fsm_core/              # FSM algorithms & unit tests (Minahil)
│   │   ├── codegen/               # C (switch/table), Python generators & benchmark (Dawar)
│   │   ├── conformance/           # W/Wp/random tests, 50 mutants & evaluation CLI (Talha)
│   │   └── runtime/               # C/Python execution & reset harness (Dawar)
│   ├── tests/                     # Backend end-to-end integration tests
│   ├── pyproject.toml
│   └── README.md
│
├── examples/                      # Starter & 6 controller FSM JSON + trace files (Qadeer)
│   ├── mealy/                     # turnstile, sequence_detector_101, coffee_machine, simple_vending_machine
│   ├── moore/                     # traffic_light, door_controller, keypad_lock, simple_moore_example
│   └── README.md
│
├── docs/                          # Shared contracts, examples, user guide, evaluation
│   ├── fsm-json-schema.md
│   ├── api-contract.md
│   ├── c-runtime-protocol.md
│   ├── controller_examples.md
│   ├── user_guide.md
│   └── evaluation.md
│
├── tests/                         # Shared integration notes
│   └── README.md
│
├── .gitignore
├── .editorconfig
├── CONTRIBUTING.md
└── README.md
```

---

## 7. Prerequisites

- **Git** (`git --version`)
- **Python 3.11+** (`python3 --version`) with `venv` and `pip`
- **Node.js 18+ (LTS recommended) and npm** (`node --version`, `npm --version`)
- **GCC or Clang** (`gcc --version`) — required for compiling and testing generated C targets (`c_switch`, `c_table`); `reference` and `python` targets work without it

---

## 8. Installation Instructions

### 1. Clone the repository

```bash
git clone https://github.com/JesterGDev/Mealy-Moore-Machine-Studio.git
cd Mealy-Moore-Machine-Studio
```

### 2. Backend setup (Python virtual environment)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # On Windows Command Prompt: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### 3. Frontend setup (Node.js)

In a separate terminal from the repository root:

```bash
cd frontend
npm install
```

---

## 9. Running the Application

### Start the Backend (Terminal 1, from `backend/`)

```bash
source .venv/bin/activate
PYTHONPATH=. uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify health in your browser or terminal (`curl http://127.0.0.1:8000/api/health`):

```json
{"status":"ok","service":"mealy-moore-studio-api","version":"0.1.0"}
```

Interactive Swagger API docs: `http://127.0.0.1:8000/docs`

### Start the Frontend (Terminal 2, from `frontend/`)

```bash
npm run dev
```

Open the URL printed by Vite (normally `http://localhost:5173`). Vite automatically proxies `/api/*` requests to `http://127.0.0.1:8000`.

---

## 10. Running Tests & Benchmarks

### Full backend test suite (from `backend/`)

```bash
source .venv/bin/activate
PYTHONPATH=. pytest -v
```

### Validate all example machines (from `backend/`)

```bash
PYTHONPATH=. python -m app.fsm_core.validate_examples ../examples
```

### Run the 6-controller, 50-mutant conformance evaluation (from `backend/`)

```bash
PYTHONPATH=. python -m app.conformance.run_evaluation ../examples
```

### Run the C switch vs. table benchmark (from `backend/`)

```bash
PYTHONPATH=. python -m app.codegen.benchmark ../examples --markdown
```

### Frontend type-check & production build (from `frontend/`)

```bash
npm run build
```

---

## 11. How Frontend and Backend Communicate

1. By default, `frontend/src/services/api.ts` calls `/api/...`, which Vite (`frontend/vite.config.ts`) proxies to `http://127.0.0.1:8000`. You can also override the API base URL via `VITE_API_BASE_URL` if serving outside the Vite dev proxy.
2. FastAPI enables CORS for local Vite/React origins (`localhost:5173`, `127.0.0.1:5173`, `localhost:3000`, `127.0.0.1:3000`).
3. Both sides exchange JSON conforming to [docs/fsm-json-schema.md](docs/fsm-json-schema.md) and [docs/api-contract.md](docs/api-contract.md).

---

## 12. FSM JSON Format (Illustrative Example)

Full specification and validation rules are documented in [docs/fsm-json-schema.md](docs/fsm-json-schema.md).

### Mealy Machine Example ([examples/mealy/simple_vending_machine.json](examples/mealy/simple_vending_machine.json))

Outputs belong to **transitions**:

```json
{
  "version": 1,
  "name": "Simple Vending Machine",
  "type": "mealy",
  "inputs": ["coin", "select"],
  "outputs": ["wait", "ready", "dispense"],
  "states": [
    {"id": "S0", "name": "Empty"},
    {"id": "S1", "name": "Has Credit"}
  ],
  "initial_state": "S0",
  "transitions": [
    {"from": "S0", "input": "coin", "to": "S1", "output": "ready"},
    {"from": "S0", "input": "select", "to": "S0", "output": "wait"},
    {"from": "S1", "input": "coin", "to": "S1", "output": "ready"},
    {"from": "S1", "input": "select", "to": "S0", "output": "dispense"}
  ]
}
```

### Moore Machine Output Convention

For `"type": "moore"`, each entry in `"states"` includes an `"output"` field and transitions omit `"output"`. During simulation of $n$ inputs:
- **Mealy:** `initial_output` is `null`; `outputs` has length $n$.
- **Moore:** `initial_output` is the initial state's output; `outputs` has length $n$ (output of each reached state).
- **Both:** `states` has length $n + 1$ (starting with `initial_state`).

---

## 13. Development Workflow

1. Pull the latest `main` branch and create a feature branch (`feature/<module>`, `fix/<issue>`, or `docs/<topic>`).
2. Work only inside your assigned directory; keep shared interfaces aligned with `docs/`.
3. Add unit/integration tests for every change and run `pytest` / `npm run build`.
4. Push your branch and open a Pull Request into `main` for review.

See [CONTRIBUTING.md](CONTRIBUTING.md) for copy-paste Git commands.

---

## 14. Team Responsibilities

| Member | Assigned Area / Folder(s) | Key Responsibilities |
| --- | --- | --- |
| **Dawar Shaheer** | Root, `docs/`, `backend/app/api/`, `backend/app/models/`, `backend/app/codegen/`, `backend/app/runtime/` | Project management, architecture, shared interfaces, C (switch & table) and Python codegen, C compile/run harness, FastAPI integration |
| **Manahil Saeed** | `backend/app/fsm_core/` | FSM data structures, validation (determinism/completeness), simulation, Mealy/Moore conversion, partition-refinement minimization, synchronous composition |
| **Rubab Naz** | `frontend/` | React + TypeScript + Vite UI, React Flow graphical FSM editor, JSON save/load, backend API integration |
| **Talha Khan** | `backend/app/conformance/` | W-method, Wp-method, seeded random testing, 50 distinct mutants, fault detection comparison |
| **Qadeer** | `examples/`, `docs/controller_examples.md`, `docs/user_guide.md`, `docs/evaluation.md` | Six realistic controller examples (Mealy & Moore), expected traces, evaluation tables, user guide |

---

## 15. Evaluation Summary

Measured results across all six controller examples (`turnstile`, `sequence_detector_101`, `coffee_machine`, `traffic_light`, `door_controller`, `keypad_lock`) are recorded in [docs/evaluation.md](docs/evaluation.md):

- **Validation & Traces:** All 6 controller JSON files pass validation (complete, deterministic) and all 18 expected traces match `simulate_machine` and generated Python/C code.
- **C Switch vs. Table:** Both styles produce identical outputs (`100%` pass on `W (k=1)` suites); table-based C is consistently more compact (4,907–5,090 B vs. 4,935–5,802 B).
- **Conformance & 50-Mutant Benchmark:** `W (k=0)` and `Wp (k=0)` detect 47/50 mutants (94.00%, missing 3 `added_state` mutants with 1 extra state); `W (k=1)` (344 inputs) and `Wp (k=1)` (316 inputs) both detect **50/50 (100.00%)**, compared with 700 inputs for random testing (`n=20, L=10, seed=42`).

---

## 16. Contributors

- **Dawar Shaheer** — Project Manager / Architecture / Backend API, Codegen & Runtime
- **Manahil Saeed** — FSM Core Algorithms
- **Rubab Naz** — Frontend & Graphical Editor
- **Talha Khan** — Conformance & Mutation Testing
- **Qadeer** — Controller Examples & Documentation
