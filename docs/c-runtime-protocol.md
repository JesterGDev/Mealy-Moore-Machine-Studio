# C Runtime & Desktop Test Harness Protocol (DRAFT)

> **Status:** **DRAFT for Team Review** (Target Sign-Off: **9 December 2026** between Dawar Shaheer and Talha Khan)

---

## 1. Design Goal

Generated C code must separate the **portable FSM core** (suitable for Arduino/embedded wrappers) from the **desktop test harness** (`backend/app/runtime/`) so automated tests can compile and execute generated C locally using `gcc` or `clang` without physical hardware.

---

## 2. Required Behaviors

1. **Both styles share one interface:** Switch-based (`style="switch"`) and table-based (`style="table"`) generated C code must implement the same `fsm_init()` / `fsm_reset()` / `fsm_step()` interface and produce identical outputs for identical input sequences.
2. **Deterministic symbol mapping:** Integer enum/index IDs in C map 1-to-1 to the ordered `inputs`, `outputs`, and `states` arrays in the FSM JSON.
3. **Per-test reset:** Before executing each test case in a suite, the runner resets the machine to `initial_state`.
4. **Moore initial output:** For Moore machines, `fsm_current_output()` (or equivalent) is read immediately after reset to record `initial_output` before applying the test's input sequence.
5. **Clear error reporting:** Any C compilation failure or non-zero runtime exit is captured and returned as a failed test result with compiler/runtime stderr.

---

## 3. Proposed Portable C Core Interface (DRAFT)

```c
void fsm_reset(void);
int  fsm_step(int input_id);     /* Returns output_id (or updates state & returns output) */
int  fsm_current_output(void);   /* For Moore machines; returns -1 for Mealy */
int  fsm_current_state(void);    /* Returns current state index */
```

Dawar and Talha should confirm this exact signature and the stdin/stdout wrapper format by **9 December 2026**.
