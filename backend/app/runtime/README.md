# `runtime` Module

**Owner:** Dawar Shaheer

## Intended Responsibilities

- Compile and run generated **C** programs on the desktop host (using `gcc`/`clang` and a portable test wrapper, without requiring physical Arduino hardware).
- Execute generated **Python** FSM programs in an isolated runner.
- Reset the target machine to its `initial_state` before every test case.
- Collect execution outputs (including Moore `initial_output`) and report compile or runtime failures clearly.
- Compare generated-program outputs against reference outputs from `fsm_core`.

## Public Interface (DRAFT — Target Sign-Off: 9 Dec 2026)

See `docs/c-runtime-protocol.md` for the proposed stdin/stdout protocol and wrapper behavior:

- `run_c_program(c_source: str, machine: dict, tests: list[dict]) -> dict`
- `run_python_program(python_source: str, machine: dict, tests: list[dict]) -> dict`
- `compare_outputs(expected: dict, actual: dict) -> bool`

## Running Tests

From `backend/`:

```bash
pytest tests/test_runtime.py
```
