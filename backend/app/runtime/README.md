# `runtime` Module

**Owner:** Dawar Shaheer

## Responsibilities

- Compile generated **C** programs on the desktop host (`gcc`, `clang`, or `cc`) with per-hash executable caching and execute them over the JSON-lines stdio protocol.
- Execute generated **Python** FSM programs via `python3` subprocesses.
- Reset the target machine to `initial_state` before every test case.
- Collect outputs (including Moore `initial_output`) and report compile/runtime errors clearly.
- Implement `run_single_test(machine, inputs, target)` for `app.conformance.run_test_suite`.

## Public Functions

- `run_reference(machine: dict, tests: list[dict]) -> dict`
- `run_generated_python(machine: dict, code: str, tests: list[dict], timeout: int = 10) -> dict`
- `run_generated_c(machine: dict, code: str, tests: list[dict], timeout: int = 10) -> dict`
- `run_single_test(machine: dict, inputs: list[str], target: str = "reference", timeout: int = 10) -> dict`

See [docs/c-runtime-protocol.md](../../../docs/c-runtime-protocol.md) for the stdio execution and reset protocol.

## Running Tests

From `backend/`:

```bash
PYTHONPATH=. pytest tests/test_backend_integration.py -v
```
