# Mealy/Moore Machine Studio — Backend

This directory holds the Python FastAPI backend, core FSM algorithms, code generators, conformance testing suite, and execution runtime.

## Folder Ownership

| Package | Owner | Planned Responsibility |
| --- | --- | --- |
| `app/api/` | Dawar Shaheer | FastAPI route definitions and HTTP error handling |
| `app/models/` | Dawar Shaheer (shared) | Pydantic schemas matching `docs/fsm-json-schema.md` and `docs/api-contract.md` |
| `app/fsm_core/` | Minahil Saeed | Validation, simulation, conversion, minimization, composition |
| `app/codegen/` | Dawar Shaheer | Switch-based C, table-based C, and Python code generation |
| `app/conformance/` | Talha Khan | W-method, Wp-method, seeded random testing, 50 mutants |
| `app/runtime/` | Dawar Shaheer | Desktop C compile/run harness, Python execution, output comparison |
| `tests/` | Team | Backend unit and API tests organized by module |

## Current integration status (Dawar, `feature/backend-integration`)

Implemented (vertical-slice foundation):
- FastAPI app (`app/main.py`) with `/api/health` and `/api/machines/*` endpoints delegating to `fsm_core`.
- Pydantic request schemas in `app/models/fsm.py`.
- Code generation: C `switch` + C `table` and Python (`app/codegen/`).
- Desktop runtime harness (`app/runtime/runner.py`) that runs reference tests and compiles/executes generated C (gcc/clang) and executes generated Python.
- `/api/tests/run` endpoint for `reference|python|c_switch|c_table` targets.
- `/api/tests/generate` is a clear `501` placeholder until Talha's conformance module is merged.

> Note: Minahil's merged core currently lives in `backend/fsm_core/` and is re-exported via `app/fsm_core` for contract compatibility. Consolidate the canonical location in a follow-up PR.

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Run API

```bash
cd backend
source .venv/bin/activate
PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

Health check: `GET http://127.0.0.1:8000/api/health`

## Run tests

```bash
cd backend
source .venv/bin/activate
PYTHONPATH=. pytest -q
```

## C runtime dependency

The C harness uses the system compiler (`gcc` or `clang`) for generated C tests. Python-only/reference tests do not require a C compiler.
