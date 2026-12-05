# Backend API & Python Interface Contract (DRAFT)

> **Status:** **DRAFT for Team Review** (Target Sign-Off: **8–9 December 2026** per [Team Plan](../Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx), Sections 4.3–4.4)
>
> All HTTP endpoints use JSON request and response bodies. Currently only `GET /api/health` is active; operation routes return `501 Not Implemented` until the underlying module is integrated.

---

## 1. Health Endpoint (Implemented)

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
  "machine": { "...FSMMachine JSON..." }
}
```

Response (`200 OK` — **DRAFT**):

```json
{
  "valid": false,
  "is_deterministic": true,
  "is_complete": false,
  "errors": [
    {
      "code": "MISSING_TRANSITION",
      "message": "State 'S1' is missing a transition for input 'select'.",
      "location": "S1:select"
    }
  ],
  "warnings": []
}
```

> **Note for team approval:** Confirm whether `errors` and `warnings` should be structured objects (`code`, `message`, `location`) as drafted in `backend/app/models/fsm.py` or plain strings.

---

### `POST /api/machines/simulate`

Request:

```json
{
  "machine": { "...FSMMachine JSON..." },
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
  "machine": { "...FSMMachine JSON..." }
}
```

Response (`200 OK` — **DRAFT**):

```json
{
  "minimized_machine": { "...FSMMachine JSON..." },
  "original_state_count": 4,
  "minimized_state_count": 2
}
```

---

### `POST /api/machines/convert`

Request:

```json
{
  "machine": { "...FSMMachine JSON..." },
  "target_type": "moore"
}
```

Response (`200 OK` — **DRAFT**):

```json
{
  "converted_machine": { "...FSMMachine JSON..." }
}
```

---

### `POST /api/machines/compose`

Request:

```json
{
  "machine_a": { "...FSMMachine JSON..." },
  "machine_b": { "...FSMMachine JSON..." }
}
```

Response (`200 OK` — **DRAFT**):

```json
{
  "combined_machine": { "...FSMMachine JSON..." }
}
```

If the two machines are incompatible, the API returns `400 Bad Request` with `{"detail": "...reason..."}`.

---

## 3. Code Generation (`codegen` — Dawar)

### `POST /api/codegen`

Request (**DRAFT**):

```json
{
  "machine": { "...FSMMachine JSON..." },
  "language": "c",
  "style": "switch"
}
```

- `language`: `"c"` or `"python"`
- `style`: `"switch"` or `"table"` (required when `language` is `"c"`, ignored for `"python"`).

Response (`200 OK` — **DRAFT**):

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

Request (**DRAFT**):

```json
{
  "machine": { "...FSMMachine JSON..." },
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

Response (`200 OK` — **DRAFT**):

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
  "warnings": []
}
```

### `POST /api/tests/run`

Request (**DRAFT**):

```json
{
  "machine": { "...FSMMachine JSON..." },
  "tests": [ "...TestCase objects..." ],
  "target": "c_switch"
}
```

- `target`: `"reference"`, `"python"`, `"c_switch"`, or `"c_table"`.

Response (`200 OK` — **DRAFT**):

```json
{
  "passed": 1,
  "failed": 0,
  "results": [
    {
      "id": "T001",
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

For invalid input payloads or domain errors (`400`/`422`/`501`), FastAPI returns:

```json
{
  "detail": "Readable description of what went wrong."
}
```

---

## 6. Shared Python Function Signatures (DRAFT)

Defined in `backend/app/` for internal backend integration:

| Function | Module | Signature |
| --- | --- | --- |
| `validate_machine` | `app.fsm_core` | `(machine: dict) -> dict` |
| `simulate_machine` | `app.fsm_core` | `(machine: dict, inputs: list[str]) -> dict` |
| `minimize_machine` | `app.fsm_core` | `(machine: dict) -> dict` |
| `convert_machine` | `app.fsm_core` | `(machine: dict, target_type: str) -> dict` |
| `compose_machines` | `app.fsm_core` | `(machine_a: dict, machine_b: dict) -> dict` |
| `generate_c` | `app.codegen` | `(machine: dict, style: str = "switch") -> dict` |
| `generate_python` | `app.codegen` | `(machine: dict) -> dict` |
| `generate_tests` | `app.conformance` | `(machine: dict, method: str, options: dict \| None = None) -> dict` |
| `run_test_suite` | `app.conformance` | `(machine: dict, tests: list[dict], target: str = "reference") -> dict` |
