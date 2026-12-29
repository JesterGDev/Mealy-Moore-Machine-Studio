# Mealy/Moore Machine Studio — Backend

Python FastAPI backend, FSM algorithms, C/Python code generators, conformance testing suite, and desktop execution runtime.

## Folder Ownership

| Package | Owner | Responsibility |
| --- | --- | --- |
| `app/api/` | Dawar Shaheer | FastAPI route definitions (`/api/health`, `/api/machines/*`, `/api/codegen`, `/api/tests/*`) |
| `app/models/` | Dawar Shaheer | Pydantic request/schema models (`app/models/fsm.py`) |
| `app/fsm_core/` | Minahil Saeed | Validation, simulation, conversion, minimization, composition, W/Wp helpers |
| `app/codegen/` | Dawar Shaheer | Switch-based C, table-based C, Python code generation, and C benchmark |
| `app/conformance/` | Talha Khan | W-method, Wp-method, seeded random testing, 50 mutants, evaluation runner |
| `app/runtime/` | Dawar Shaheer | Desktop C compile/run harness (GCC/Clang), Python execution, output comparison |
| `tests/` | Team | Backend end-to-end API and runtime integration tests |

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run API

```bash
cd backend
source .venv/bin/activate
PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

Health check: `GET http://127.0.0.1:8000/api/health`  
Swagger UI: `http://127.0.0.1:8000/docs`

## Run Tests and CLIs

```bash
cd backend
source .venv/bin/activate

# Full backend test suite (fsm_core + conformance + API/runtime integration)
PYTHONPATH=. pytest -v

# Validate all example machines
PYTHONPATH=. python -m app.fsm_core.validate_examples ../examples

# Run 6-controller, 50-mutant conformance evaluation
PYTHONPATH=. python -m app.conformance.run_evaluation ../examples

# Benchmark switch-based vs table-based C code
PYTHONPATH=. python -m app.codegen.benchmark ../examples --markdown
```

## C Runtime Dependency

The `c_switch` and `c_table` targets use a system C compiler (`gcc`, `clang`, or `cc` on `PATH`). Reference and Python targets work without a C compiler.
