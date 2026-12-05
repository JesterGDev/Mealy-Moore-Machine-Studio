# `codegen` Module

**Owner:** Dawar Shaheer

## Intended Responsibilities

- Generate portable **C** state-machine implementations in **switch-based** style (`style="switch"`).
- Generate portable **C** state-machine implementations in **table-based** style (`style="table"`).
- Generate standalone **Python** state-machine implementations.
- Keep the generated C core clean and suitable for both the desktop test harness (`backend/app/runtime/`) and an optional Arduino wrapper.

## Public Interface (DRAFT — Target Sign-Off: 9 Dec 2026)

- `generate_c(machine: dict, style: str = "switch") -> dict`
- `generate_python(machine: dict) -> dict`

## Running Tests

From `backend/`:

```bash
pytest tests/test_codegen.py
```
