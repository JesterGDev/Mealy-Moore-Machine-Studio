# Mealy/Moore Machine Studio — Backend

Python FastAPI backend and modular packages for FSM algorithms, C/Python code generation, conformance testing, and execution runtime.

## Folder Ownership

| Package | Owner | Responsibility |
| --- | --- | --- |
| `app/api/` | Dawar Shaheer | FastAPI route definitions and HTTP error handling |
| `app/models/` | Dawar Shaheer (shared) | Pydantic schemas matching `docs/fsm-json-schema.md` and `docs/api-contract.md` |
| `app/fsm_core/` | Minahil Saeed | Validation, simulation, conversion, minimization, composition |
| `app/codegen/` | Dawar Shaheer | Switch-based C, table-based C, and Python code generation |
| `app/conformance/` | Talha Khan | W-method, Wp-method, seeded random testing, 50 mutants |
| `app/runtime/` | Dawar Shaheer | Desktop C compile/run harness, Python execution, output comparison |

## Setup (Virtual Environment)

From this `backend/` directory:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -e ".[dev]"
```

## Run the API Server

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Test the health endpoint:

```bash
curl http://127.0.0.1:8000/api/health
```

Interactive Swagger docs: `http://127.0.0.1:8000/docs`

## Run Backend Tests

```bash
source .venv/bin/activate
pytest
```
