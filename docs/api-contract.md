# Backend API & Python Interface Contract

> **Status:** Implemented and verified against `backend/app/api/`, `backend/app/models/fsm.py`, and `frontend/src/components/Operations.tsx`.

All HTTP endpoints use JSON request and response bodies. Interactive OpenAPI/Swagger documentation is available at `http://127.0.0.1:8000/docs` when running the backend.

---

## 1. Health Endpoints

### `GET /`

Response (`200 OK`):

```json
{
  "status": "ok",
  "service": "mealy-moore-studio-api"
}
```

### `GET /api/health`

Response (`200 OK`):

```json
{
  "status": "ok",
  "service": "mealy-moore-studio-api",
  "version": "0.1.0"
}
```

---

## 2. Machine Operations (`fsm_core` — Minahil)

### `POST /api/machines/validate`

Request:

```json
{
  "machine": { "...FSM JSON..." }
}
```

Response (`200 OK`):

```json
{
  "valid": true,
  "deterministic": true,
  "complete": false,
  "is_deterministic": true,
  "is_complete": false,
  "errors": [],
  "warnings": [
    "Incomplete: state 'S1' has no transition for input(s): select."
  ],
  "missing_transitions": [
    {"state": "S1", "input": "select"}
  ]
}
```

---

### `POST /api/machines/simulate`

Request:

```json
{
  "machine": { "...FSM JSON..." },
  "inputs": ["coin", "select"]
}
```

Response (`200 OK`):

```json
{
  "states": ["S0", "S1", "S0"],
  "initial_output": null,
  "outputs": ["ready", "dispense"],
  "final_state": "S0"
}
```

For a Moore machine starting at `S0` (`"output": "idle"`), `initial_output` is `"idle"`.

---

### `POST /api/machines/minimize`

Request:

```json
{
  "machine": { "...FSM JSON..." }
}
```

Response (`200 OK`):

```json
{
  "machine": { "...minimized FSM JSON..." },
  "original_state_count": 4,
  "minimized_state_count": 2,
  "removed_unreachable": [],
  "merged_states": [["S1", "S3"]]
}
```

---

### `POST /api/machines/convert`

Request:

```json
{
  "machine": { "...FSM JSON..." },
  "target_type": "moore",
  "initial_output": null
}
```

- `target_type`: `"mealy"` or `"moore"`
- `initial_output` *(optional)*: output symbol for the initial Moore state when converting Mealy → Moore (defaults to the first declared output).

Response (`200 OK`):

```json
{
  "converted_machine": { "...FSM JSON..." }
}
```

---

### `POST /api/machines/compose`

Request:

```json
{
  "machine_a": { "...FSM JSON..." },
  "machine_b": { "...FSM JSON..." }
}
```

Response (`200 OK`):

```json
{
  "combined_machine": { "...FSM JSON..." }
}
```

If the two machines are incompatible (e.g., different `type` or `inputs`), the API returns `400 Bad Request` with `{"detail": {"message": "...", "errors": [...]}}`.

---

## 3. Code Generation (`codegen` — Dawar)

### `POST /api/codegen`

Request:

```json
{
  "machine": { "...FSM JSON..." },
  "language": "c",
  "style": "switch"
}
```

- `language`: `"c"` or `"python"`
- `style`: `"switch"` or `"table"` (used when `language` is `"c"`, defaults to `"switch"`).

Response (`200 OK`):

```json
{
  "code": "/* generated C source */",
  "filename": "simple_vending_machine_switch.c",
  "warnings": []
}
```

---

## 4. Conformance & Mutant Testing (`conformance` — Talha + `runtime` — Dawar)

### Test Case Schema

```json
{
  "id": "T001",
  "inputs": ["coin", "select"],
  "expected": {
    "initial_output": null,
    "outputs": ["ready", "dispense"]
  }
}
```

### `POST /api/tests/generate`

Request:

```json
{
  "machine": { "...FSM JSON..." },
  "method": "w",
  "options": {
    "extra_states": 0
  }
}
```

- `method`: `"w"`, `"wp"`, or `"random"`
- `options`:
  - For `"w"` / `"wp"`: `{"extra_states": <int >= 0>}`
  - For `"random"`: `{"num_tests": <int>, "max_length": <int>, "seed": <int>}`

Response (`200 OK`):

```json
{
  "tests": [
    {
      "id": "T001",
      "inputs": ["coin"],
      "expected": {
        "initial_output": null,
        "outputs": ["ready"]
      }
    }
  ],
  "total_tests": 1,
  "warnings": [],
  "method": "w",
  "options": {"extra_states": 0},
  "metadata": {}
}
```

### `POST /api/tests/run`

Request:

```json
{
  "machine": { "...FSM JSON..." },
  "tests": [ "...TestCase objects..." ],
  "target": "c_switch"
}
```

- `target`: `"reference"`, `"python"`, `"c_switch"`, or `"c_table"`.

Response (`200 OK`):

```json
{
  "target": "c_switch",
  "total": 1,
  "passed": 1,
  "failed": 0,
  "results": [
    {
      "id": "T001",
      "inputs": ["coin"],
      "passed": true,
      "expected": { "initial_output": null, "outputs": ["ready"] },
      "actual": { "initial_output": null, "outputs": ["ready"] },
      "error": null
    }
  ]
}
```

---

## 5. Error Format

- **Domain errors (`400 Bad Request`):**

```json
{
  "detail": {
    "message": "Readable summary of the error.",
    "errors": ["Detailed reason 1", "..."]
  }
}
```

- **Request schema errors (`422 Unprocessable Entity`):** FastAPI/Pydantic list of validation errors.

---

## 6. Shared Python Function Signatures

| Function | Module | Signature |
| --- | --- | --- |
| `validate_machine` | `app.fsm_core` | `(machine: dict) -> dict` |
| `simulate_machine` | `app.fsm_core` | `(machine: dict, inputs: list[str]) -> dict` |
| `minimize_machine` | `app.fsm_core` | `(machine: dict) -> dict` |
| `convert_machine` | `app.fsm_core` | `(machine: dict, target_type: str, initial_output: str \| None = None) -> dict` |
| `compose_machines` | `app.fsm_core` | `(machine_a: dict, machine_b: dict) -> dict` |
| `get_test_helpers` | `app.fsm_core` | `(machine: dict) -> dict` |
| `generate_c` | `app.codegen` | `(machine: dict, style: str = "switch") -> dict` |
| `generate_python` | `app.codegen` | `(machine: dict) -> dict` |
| `generate_tests` | `app.conformance` | `(machine: dict, method: str, options: dict \| None = None) -> dict` |
| `run_test_suite` | `app.conformance` | `(machine: dict, tests: list[dict], target: str = "reference", runner=None) -> dict` |
| `run_single_test` | `app.runtime` | `(machine: dict, inputs: list[str], target: str = "reference", timeout: int = 10) -> dict` |
