# `codegen` Module

**Owner:** Dawar Shaheer

## Responsibilities

- Generate portable **C** state-machine implementations in **switch-based** style (`style="switch"`).
- Generate portable **C** state-machine implementations in **table-based** style (`style="table"`).
- Generate standalone **Python** state-machine implementations (`generate_python`).
- Provide a reproducible switch-vs-table C benchmark across the six controller examples (`app.codegen.benchmark`).

Both C styles expose the same core API (`fsm_reset`, `fsm_step`, `fsm_current_output`, `fsm_current_state`) plus a JSON-lines stdio test harness used by `app.runtime`.

## Public Functions

- `generate_c(machine: dict, style: str = "switch") -> dict` — returns `{"code": str, "filename": str, "warnings": list[str]}`
- `generate_python(machine: dict) -> dict` — returns `{"code": str, "filename": str, "warnings": list[str]}`

## Running Benchmark & Tests

From `backend/`:

```bash
PYTHONPATH=. pytest tests/test_backend_integration.py -v
PYTHONPATH=. python -m app.codegen.benchmark ../examples --markdown
```
