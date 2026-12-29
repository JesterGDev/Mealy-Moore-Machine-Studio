# C Runtime & Desktop Test Harness Protocol

> **Status:** Implemented in `backend/app/codegen/c_generator.py` and `backend/app/runtime/runner.py`.

---

## 1. Design Goal

Generated C code separates the **portable FSM core** (`fsm_reset`, `fsm_step`, `fsm_current_output`, `fsm_current_state` — usable directly in embedded/Arduino wrappers) from the **desktop test harness** (`main()` JSON-lines stdio loop) so `backend/app/runtime/` can compile and test generated C locally using `gcc`, `clang`, or `cc` without physical hardware.

---

## 2. Portable C Core Interface

```c
void fsm_reset(void);
int  fsm_step(int input_id);     /* Returns output index, or -1 if undefined */
int  fsm_current_output(void);   /* Output index for Moore; -1 for Mealy */
int  fsm_current_state(void);    /* Current state index */
```

- Both switch-based (`style="switch"`) and table-based (`style="table"`) C generators implement the exact same functions and index mappings (ordered by the JSON `states`, `inputs`, and `outputs` arrays).

---

## 3. Desktop Stdio Protocol

One JSON command per line on `stdin`, one JSON response per line on `stdout`:

| Command | Response |
| --- | --- |
| `{"cmd":"reset"}` | `{"ok":true,"state":<int>,"state_name":"...","output":<str\|null>}` |
| `{"cmd":"step","input":<str\|int>}` | `{"ok":true,"state":<int>,"state_name":"...","output":<str\|null>}` |
| `{"cmd":"output"}` | `{"ok":true,"output":<str\|null>}` |
| `{"cmd":"state"}` | `{"ok":true,"state":<int>,"state_name":"..."}` |
| `{"cmd":"info"}` | `{"ok":true,"type":"mealy\|moore","num_states":N,"num_inputs":M,"num_outputs":K}` |
| `{"cmd":"quit"}` | `{"ok":true,"bye":true}` |

- Every test case begins with `{"cmd":"reset"}` to restore `FSM_INITIAL_STATE` and capture Moore `initial_output` (or `null` for Mealy).
- Compile errors or runtime failures are caught by `app.runtime.runner` and returned per test case with compiler/runtime diagnostics.
