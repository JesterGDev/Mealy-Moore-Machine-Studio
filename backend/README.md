# Mealy/Moore Machine Studio — Backend

This directory will hold the Python FastAPI backend, core FSM algorithms, code generators, conformance testing suite, and execution runtime.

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
