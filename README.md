# Mealy/Moore Machine Studio

A visual Mealy and Moore finite-state machine design studio with simulation, minimization, code generation, and conformance testing.

---

## 1. Project Overview

**Mealy/Moore Machine Studio** is a university Theory of Automata project built as a modular web application. It enables users to design Mealy and Moore finite-state machines (FSMs) visually, validate their formal properties, simulate input sequences, transform and minimize machines, generate executable C and Python code, and verify generated implementations using formal conformance testing and mutation analysis.

- **Submission Deadline:** 30 December 2026
- **Internal Completion Target:** 27 December 2026 (28–29 December reserved for final testing and fixes)
- **Planning Document:** [Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx](Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx)

---

## 2. Problem Statement and Purpose

In Theory of Automata and embedded systems courses, students often study Mealy/Moore models, partition-refinement minimization, Mealy/Moore equivalence conversions, and conformance testing (such as W-method and Wp-method) purely on paper. Bridging the gap between formal state machines and reliable embedded/software implementations requires:

1. Making the behavioral difference between **Mealy** (output on transitions) and **Moore** (output on states) concrete and testable.
2. Enforcing formal properties (determinism, completeness, structural validity) rather than silently hiding errors.
3. Generating clean, deterministic C (for desktop testing and embedded/Arduino-style wrappers) and Python code directly from verified FSM specifications.
4. Evaluating conformance test suites (W-method, Wp-method, and seeded random testing) against intentionally faulty implementations (**mutants**) to measure fault detection.

---

## 3. Planned Features

> **Status note:** This repository is currently at the **initial architecture and development environment setup** stage. Features below are explicitly labeled with their current status.

| Category | Feature | Status |
| --- | --- | --- |
| **Setup & Contracts** | Repository structure, dev environments, `GET /api/health`, draft JSON & API contracts, sample fixtures | **Implemented** |
| **Graphical Editor** | Visual React Flow canvas to create/edit states, transitions, Mealy/Moore outputs, save/load JSON | **Planned** |
| **FSM Validation** | Structural validation, determinism check, completeness check | **Planned** |
| **FSM Simulation** | Step/sequence simulation following the shared Mealy/Moore output convention | **Planned** |
| **FSM Transformations** | Mealy ↔ Moore conversion, partition-refinement minimization, synchronous composition | **Planned** |
| **Code Generation** | C switch-based generator, C table-based generator, Python generator | **Planned** |
| **C/Python Runtime** | Compile and execute generated C/Python against test suites with per-test reset | **Planned** |
| **Conformance & Mutation** | W-method, Wp-method, seeded random testing, and 50 distinct mutants | **Planned** |
| **Examples & Evaluation** | Six controller examples, expected traces, and empirical evaluation tables | **Planned** |
| **Stretch Goals** | L* learning for Mealy machines, hierarchical statecharts, Arduino/Wokwi wrapper | **Planned (Stretch)** |

---

## 4. Technology Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| **Frontend** | React, TypeScript, Vite, React Flow (`@xyflow/react`) | Graphical FSM editor and result viewer |
| **Backend API** | Python 3, FastAPI, Uvicorn, Pydantic | HTTP REST API and request/response validation |
| **Core Algorithms** | Python | FSM validation, simulation, conversion, minimization, composition |
| **Code Generation** | Python → C & Python | Switch-based C, table-based C, and Python code generators |
| **Conformance & Runtime** | Python, GCC/Clang (desktop C harness) | W/Wp/random test generation, mutant testing, C compilation & execution |
| **Data Exchange** | JSON | Shared FSM schema and API payloads |
| **Testing** | pytest (backend), TypeScript/Vite build (frontend) | Automated unit and integration tests |

---

## 5. System Architecture

The application keeps the frontend and backend strictly separated and communicates exclusively over HTTP JSON APIs:

```text
+-----------------------------------+        HTTP / JSON        +-----------------------------------+
|      Frontend (React + Vite)      | <-----------------------> |     Backend API (FastAPI)         |
|  - React Flow graphical editor    |   VITE_API_BASE_URL       |  - /api/health                    |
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
- **Backend API** (`backend/app/api/`) validates HTTP payloads via Pydantic (`backend/app/models/`) and delegates to pure Python packages (`fsm_core`, `codegen`, `conformance`, `runtime`).
- **Desktop C Harness** (`backend/app/runtime/`) compiles generated C code locally with GCC/Clang for repeatable automated conformance testing without requiring physical Arduino hardware.

---

## 6. Repository Structure

```text
mealy-moore-studio/
│
├── Documentation/                 # Existing project planning & team plan (preserved untouched)
│   └── Mealy_Moore_Machine_Studio_Team_Plan.docx
│
├── frontend/                      # React + TypeScript + Vite + React Flow UI (Rubab)
│   ├── public/                    # Static assets
│   ├── src/
│   │   ├── components/            # Reusable UI and canvas components
│   │   ├── pages/                 # Application views / landing page
│   │   ├── services/              # Backend HTTP API client
│   │   ├── types/                 # Shared TypeScript interfaces (DRAFT)
│   │   ├── App.tsx                # Root React component
│   │   └── main.tsx               # Vite entry point
│   ├── .env.example               # Frontend environment variable template
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── README.md
│
├── backend/                       # FastAPI backend & Python packages
│   ├── app/
│   │   ├── main.py                # FastAPI entrypoint & CORS setup
│   │   ├── api/                   # Route handlers (Dawar)
│   │   ├── models/                # Pydantic schemas & API contracts (DRAFT)
│   │   ├── fsm_core/              # FSM data structures & algorithms (Minahil)
│   │   ├── codegen/               # C (switch/table) & Python generators (Dawar)
│   │   ├── conformance/           # W, Wp, random, and mutant testing (Talha)
│   │   └── runtime/               # C/Python execution & comparison harness (Dawar)
│   ├── tests/                     # Backend unit & API tests (organized by module)
│   ├── pyproject.toml             # Python dependencies and pytest configuration
│   └── README.md
│
├── examples/                      # Sample & controller FSM JSON files (Qadeer)
│   ├── mealy/                     # Mealy machine JSON examples
│   ├── moore/                     # Moore machine JSON examples
│   └── README.md
│
├── docs/                          # Shared interface specs & project documentation
│   ├── fsm-json-schema.md         # DRAFT FSM JSON v1 format & validation rules
│   ├── api-contract.md            # DRAFT HTTP endpoints & request/response schemas
│   └── c-runtime-protocol.md      # DRAFT C test harness & execution protocol
│
├── tests/                         # Cross-module & end-to-end integration tests
│   └── README.md
│
├── .gitignore
├── .editorconfig
├── CONTRIBUTING.md                # Beginner-friendly Git & PR workflow guide
└── README.md                      # You are here
```

---

## 7. Prerequisites

Install the following tools on your development machine:

- **Git** (`git --version`)
- **Python 3.11+** (`python3 --version`) with `venv` and `pip`
- **Node.js 18+ (LTS recommended) and npm** (`node --version`, `npm --version`)
- **GCC or Clang** (`gcc --version`) — needed later for compiling generated C programs in `runtime/`

---

## 8. Installation Instructions

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/mealy-moore-studio.git
cd mealy-moore-studio
```

### 2. Backend setup (Python virtual environment)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # On Windows PowerShell: .venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -e ".[dev]"
```

### 3. Frontend setup (Node.js)

Open a new terminal in the repository root:

```bash
cd frontend
cp .env.example .env
npm install
```

---

## 9. Running the Backend

From the `backend/` folder with your virtual environment activated:

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify the backend health endpoint in your browser or terminal:

```bash
curl http://127.0.0.1:8000/api/health
```

Expected response:

```json
{"status":"ok","service":"mealy-moore-studio-api","version":"0.1.0"}
```

Interactive FastAPI Swagger docs are available at `http://127.0.0.1:8000/docs`.

---

## 10. Running the Frontend

From the `frontend/` folder:

```bash
npm run dev
```

Vite will print the local URL (typically `http://localhost:5173`). Make sure `frontend/.env` contains:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

---

## 11. Running Tests

### Backend tests (`pytest`)

From the `backend/` folder with `.venv` activated:

```bash
pytest
```

### Frontend type-check and build check

From the `frontend/` folder:

```bash
npm run build
```

---

## 12. How Frontend and Backend Communicate

1. The frontend reads the backend URL from `VITE_API_BASE_URL` (default `http://127.0.0.1:8000`) inside `frontend/src/services/api.ts`.
2. FastAPI enables CORS for local Vite origins (`http://localhost:5173` and `http://127.0.0.1:5173`).
3. Both sides exchange JSON matching the shared FSM schema ([docs/fsm-json-schema.md](docs/fsm-json-schema.md)) and REST API contract ([docs/api-contract.md](docs/api-contract.md)).
4. While backend operations are under development, placeholder routes return HTTP `501 Not Implemented` with a descriptive message rather than fake algorithm output.

---

## 13. FSM JSON Format (Illustrative Example)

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

## 14. Development Workflow

1. Pull the latest `main` branch and create a feature branch (`feature/<module>`, `fix/<issue>`, or `docs/<topic>`).
2. Work only inside your assigned directory; use sample JSON or mocks if an upstream dependency is still in progress.
3. Add unit tests for every new function or endpoint.
4. Push your branch and open a Pull Request into `main` for review.

See [CONTRIBUTING.md](CONTRIBUTING.md) for copy-paste Git commands.

---

## 15. Team Responsibilities

| Member | Assigned Area / Folder(s) | Key Responsibilities |
| --- | --- | --- |
| **Dawar Shaheer** | Root, `docs/`, `backend/app/api/`, `backend/app/models/`, `backend/app/codegen/`, `backend/app/runtime/` | Project management, architecture, shared interfaces, C (switch & table) and Python codegen, C compile/run harness, FastAPI integration |
| **Minahil Saeed** | `backend/app/fsm_core/` | FSM data structures, validation (determinism/completeness), simulation, Mealy/Moore conversion, partition-refinement minimization, synchronous composition |
| **Rubab Naz** | `frontend/` | React + TypeScript + Vite UI, React Flow graphical FSM editor, JSON save/load, backend API integration |
| **Talha Khan** | `backend/app/conformance/` | W-method, Wp-method, seeded random testing, 50 distinct mutants, fault detection comparison |
| **Qadeer** | `examples/`, assigned `docs/` | Six realistic controller examples (Mealy & Moore), expected traces, evaluation tables, screenshots, user guide |

---

## 16. Current Development Status

- **Phase:** Initial Repository & Environment Setup
- **Completed:**
  - Modular folder structure for frontend, backend, examples, docs, and tests
  - Backend FastAPI skeleton (`GET /api/health` + `501` placeholder routes) and Pydantic DRAFT models
  - Module placeholder files with documented public interfaces (`fsm_core`, `codegen`, `conformance`, `runtime`)
  - Frontend React + TypeScript + Vite + React Flow skeleton with landing page and API service structure
  - Draft interface specifications (`docs/fsm-json-schema.md`, `docs/api-contract.md`, `docs/c-runtime-protocol.md`)
  - Initial Mealy and Moore sample JSON files in `examples/`
- **Next Milestones (per Team Plan):**
  - **7 Dec 2026:** Team review and sign-off on FSM JSON Schema v1
  - **8–9 Dec 2026:** Finalize API contract, public Python function signatures, and C runner protocol
  - **13 Dec 2026:** First vertical slice (load, validate, simulate, save, initial codegen/test demo)
  - **27 Dec 2026:** Internal feature completion target
  - **30 Dec 2026:** Final university submission

---

## 17. Project Evaluation Scope

Once modules are implemented, the team will record measured results (no estimated values) across six controller examples:

- Original vs. minimized state counts (`Minahil + Qadeer`)
- Mealy vs. Moore state and transition counts (`Minahil + Qadeer`)
- Switch-based vs. table-based C code size and execution metrics on identical test inputs (`Dawar`)
- W-method vs. Wp-method vs. random testing suite sizes, input lengths, and mutant detection across 50 distinct mutants (`Talha`)
- Extra-state bound ($m$) sensitivity experiments (`Talha`)
- Expected traces vs. actual simulator output and working UI screenshots (`Qadeer + Minahil + Rubab`)

---

## 18. Contributors

- **Dawar Shaheer** — Project Manager / Architecture / Backend API & Codegen
- **Minahil Saeed** — FSM Core Algorithms
- **Rubab Naz** — Frontend & Graphical Editor
- **Talha Khan** — Conformance & Mutation Testing
- **Qadeer** — Controller Examples & Documentation
