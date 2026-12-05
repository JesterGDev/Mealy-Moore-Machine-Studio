# FSM JSON Schema Specification (v1 — DRAFT)

> **Status:** **DRAFT for Team Review** (Target Sign-Off: **7 December 2026** per [Team Plan](../Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx), Section 4.1)
>
> **Reviewers:** Dawar Shaheer (author), Minahil Saeed (FSM core check), Rubab Naz (editor), Talha Khan (conformance), Qadeer (examples).

---

## 1. Top-Level Structure

Every saved FSM `.json` file and API `machine` object contains the following fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `version` | integer | Yes | Schema version. Currently `1`. |
| `name` | string | Yes | Human-readable machine name. |
| `type` | `"mealy"` \| `"moore"` | Yes | Machine model type. |
| `inputs` | array of strings | Yes | Input alphabet ($\Sigma$). Case-sensitive, no spaces recommended (e.g. `coin`, `button_press`). |
| `outputs` | array of strings | Yes | Output alphabet ($\Lambda$). Case-sensitive, no spaces recommended. |
| `states` | array of State objects | Yes | Finite set of states ($Q$). |
| `initial_state` | string | Yes | ID of the starting state ($q_0$). Must match one `state.id` in `states`. |
| `transitions` | array of Transition objects | Yes | Transition relation ($\delta$ and, for Mealy, $\lambda$). |

---

## 2. State Representation

Each item in `states` is an object:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `id` | string | Yes | Unique state identifier (e.g. `"S0"`). Referenced by `initial_state`, `from`, and `to`. |
| `name` | string | Yes | Human-readable label shown in the editor (e.g. `"Empty"`). |
| `output` | string \| null | Moore: **Yes** / Mealy: **No** | Output symbol emitted while in this state. Must be in `outputs` for Moore machines. |
| `position` | `{"x": number, "y": number}` | No (**DRAFT**) | Optional UI layout coordinates for React Flow. Ignored by `fsm_core`, `codegen`, and `conformance`. |

---

## 3. Transition Representation

Each item in `transitions` is an object:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `from` | string | Yes | Source state `id`. Must exist in `states`. |
| `input` | string | Yes | Input symbol. Must exist in `inputs`. |
| `to` | string | Yes | Destination state `id`. Must exist in `states`. |
| `output` | string \| null | Mealy: **Yes** / Moore: **No** | Output symbol emitted by this transition. Must exist in `outputs` for Mealy machines. |

---

## 4. Mealy vs. Moore Output Convention

### In JSON
- **Mealy (`"type": "mealy"`):** Outputs belong on **transitions** (`transition.output`). States must not rely on state outputs.
- **Moore (`"type": "moore"`):** Outputs belong on **states** (`state.output`). Transitions omit `output`.

### During Simulation & Testing (for $n$ inputs)
- **`states` path:** Length $n + 1$, starting with `initial_state`, followed by the state reached after each input.
- **Mealy:** `initial_output` is `null`; `outputs` has length $n$ (one output per transition taken).
- **Moore:** `initial_output` is the output of `initial_state` before any input is read; `outputs` has length $n$ (the output of each destination state reached after each input).
- **Reset rule:** Every conformance test case resets the machine back to `initial_state` before running.

---

## 5. Validation Rules

`validate_machine` checks:

1. **Structural validity:**
   - Required top-level fields exist and `type` is `"mealy"` or `"moore"`.
   - Every state has a unique non-empty `id`.
   - `initial_state` matches an existing state `id`.
   - Every transition's `from` and `to` match existing state `ids`.
   - Every transition's `input` is in `inputs`.
   - Every output used by a Moore state or Mealy transition is in `outputs`.
   - Mealy transitions provide `output`; Moore states provide `output`.
2. **Determinism:**
   - No two transitions share the same `(from, input)` pair.
3. **Completeness:**
   - Every `(state.id, input)` pair has a defined transition. Missing transitions must be reported explicitly (never silently auto-added).

---

## 6. Examples

- Mealy: [../examples/mealy/simple_vending_machine.json](../examples/mealy/simple_vending_machine.json)
- Moore: [../examples/moore/simple_moore_example.json](../examples/moore/simple_moore_example.json)
