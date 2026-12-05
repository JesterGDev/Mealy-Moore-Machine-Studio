# `fsm_core` Module

**Owner:** Minahil Saeed

## Intended Responsibilities

- Internal FSM data structures for Mealy and Moore finite-state machines.
- Structural, determinism, and completeness validation (without silently inventing missing transitions).
- Input-sequence simulation following the shared Mealy/Moore output convention (`docs/fsm-json-schema.md`).
- Mealy ↔ Moore conversion preserving observable behavior.
- State minimization using partition refinement, reporting state counts before and after.
- Synchronous composition of compatible FSMs (or clear incompatibility errors).

## Public Interface (DRAFT — Target Sign-Off: 9 Dec 2026)

All public functions live in `app.fsm_core` and accept/return JSON-compatible dictionaries matching `docs/fsm-json-schema.md`:

- `validate_machine(machine: dict) -> dict`
- `simulate_machine(machine: dict, inputs: list[str]) -> dict`
- `minimize_machine(machine: dict) -> dict`
- `convert_machine(machine: dict, target_type: str) -> dict`
- `compose_machines(machine_a: dict, machine_b: dict) -> dict`

## Running Tests

From `backend/`:

```bash
pytest tests/test_fsm_core.py
```
