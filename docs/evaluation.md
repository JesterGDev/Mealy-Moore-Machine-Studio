# Evaluation

> **Rule:** only measured results go into these tables. Nothing here is estimated. Sections 1–6 contain measured outputs from the working modules; Section 7 lists screenshots to capture from the running browser UI before submission.

## 1. Original vs minimized state counts (Minahil + Qadeer)

Measured with Minahil's `minimize_machine` (`fsm_core`, main at commit d520e96) on the six controller files. Original counts match the JSON files.

| Controller | Type | Original states | Minimized states | Reduced? |
|---|---|---|---|---|
| Turnstile | Mealy | 2 | 2 | No |
| Sequence Detector 101 | Mealy | 3 | 3 | No |
| Coffee Machine | Mealy | 3 | 3 | No |
| Traffic Light | Moore | 3 | 3 | No |
| Automatic Door Controller | Moore | 4 | 4 | No |
| Keypad Lock | Moore | 3 | 3 | No |

All six controllers are already minimal, so minimization does not reduce any of them.

## 2. Mealy vs Moore state and transition counts (Minahil + Qadeer)

Measured with Minahil's `convert_machine` (`fsm_core`, main at commit d520e96). Mealy machines were converted to Moore and Moore machines to Mealy. The Mealy to Moore conversion needs a placeholder initial output (default: the first declared output), as described in the `fsm_core` README. Converted machines were checked with `validate_machine` and are valid.

| Controller | Original type | States (original) | Transitions (original) | Converted type | States (converted) | Transitions (converted) | States after minimizing converted |
|---|---|---|---|---|---|---|---|
| Turnstile | Mealy | 2 | 4 | Moore | 5 | 10 | 5 |
| Sequence Detector 101 | Mealy | 3 | 6 | Moore | 4 | 8 | 4 |
| Coffee Machine | Mealy | 3 | 9 | Moore | 9 | 27 | 9 |
| Traffic Light | Moore | 3 | 6 | Mealy | 3 | 6 | 3 |
| Automatic Door Controller | Moore | 4 | 12 | Mealy | 4 | 12 | 4 |
| Keypad Lock | Moore | 3 | 6 | Mealy | 3 | 6 | 3 |

## 3. Switch-based vs table-based C code (Dawar)

Measured with `PYTHONPATH=. python -m app.codegen.benchmark ../examples --repeats 50 --markdown` (`app.codegen.generate_c` + `app.runtime.runner`).

- **Environment:** `Linux 7.3.8-1-cachyos (x86_64)`, CPU `AMD Ryzen 3 3250U with Radeon Graphics`, compiler `gcc (GCC) 16.2.1 20261122` (`-O2 -std=c11 -Wall -Wextra`), Python `3.14.10`.
- **Test inputs:** Each controller's `W (k=1)` conformance suite (per-test reset, identical inputs for both styles, 100% pass rate against reference outputs) averaged over 50 suite runs.

| Controller | Tests (inputs) | Switch: code size | Table: code size | Switch: run time (per suite) | Table: run time (per suite) | Match |
|---|---:|---:|---:|---:|---:|---|
| Turnstile | 6 (22) | 4935 B (125 lines) | 4907 B (123 lines) | 0.63 ms | 0.55 ms | Yes (6/6) |
| Sequence Detector 101 | 16 (76) | 5125 B (132 lines) | 4937 B (125 lines) | 1.86 ms | 1.99 ms | Yes (16/16) |
| Coffee Machine | 21 (87) | 5296 B (135 lines) | 5003 B (125 lines) | 2.25 ms | 2.28 ms | Yes (21/21) |
| Traffic Light | 8 (26) | 5293 B (132 lines) | 4983 B (124 lines) | 0.63 ms | 0.67 ms | Yes (8/8) |
| Automatic Door Controller | 27 (99) | 5802 B (143 lines) | 5090 B (126 lines) | 2.60 ms | 2.79 ms | Yes (27/27) |
| Keypad Lock | 8 (34) | 5293 B (132 lines) | 4983 B (124 lines) | 0.84 ms | 0.91 ms | Yes (8/8) |

Both C styles produce identical outputs to the reference simulator across every test case. Table-based C code is consistently more compact (4,907–5,090 B) than switch-based C code (4,935–5,802 B), especially as the state/transition count grows (e.g., Automatic Door Controller: 126 vs 143 lines). Execution times per suite are within ~0.2 ms of each other and are dominated by JSON-lines stdio IPC with the Python test harness.

## 4. W-method vs Wp-method vs random testing (Talha)

Measured with Talha's conformance module (`app.conformance.run_evaluation`, `main` branch, seed 42). 50 distinct mutants (M001 to M050) are spread over the six controllers. A mutant counts as detected when at least one test in the suite fails on it.

### 4.1 Aggregate over all six controllers (50 mutants)

| Method | Total tests | Total input length | Mutants detected | Survived | Detection rate |
|---|---:|---:|---:|---:|---:|
| W (k=0) | 35 | 106 | 47/50 | 3 | 94.00% |
| Wp (k=0) | 33 | 99 | 47/50 | 3 | 94.00% |
| W (k=1) | 86 | 344 | 50/50 | 0 | 100.00% |
| Wp (k=1) | 80 | 316 | 50/50 | 0 | 100.00% |
| Random (n=20, L=10, seed=42) | 120 | 700 | 50/50 | 0 | 100.00% |

The 316 inputs reported earlier is the Wp-method suite at k = 1 and the 700 inputs is the random suite (20 tests per controller, 120 tests in total). Both are **total input length summed over all six controllers**.

### 4.2 Per-controller results

| Controller | Type | Method | Suite size (tests) | Total input length | Mutants detected |
|---|---|---|---:|---:|---:|
| Coffee Machine | Mealy | W (k=0) | 7 | 22 | 9/9 |
| Coffee Machine | Mealy | Wp (k=0) | 7 | 22 | 9/9 |
| Coffee Machine | Mealy | W (k=1) | 21 | 87 | 9/9 |
| Coffee Machine | Mealy | Wp (k=1) | 21 | 87 | 9/9 |
| Coffee Machine | Mealy | Random (n=20, L=10, seed=42) | 20 | 110 | 9/9 |
| Sequence Detector 101 (overlapping) | Mealy | W (k=0) | 8 | 30 | 9/9 |
| Sequence Detector 101 (overlapping) | Mealy | Wp (k=0) | 6 | 23 | 9/9 |
| Sequence Detector 101 (overlapping) | Mealy | W (k=1) | 16 | 76 | 9/9 |
| Sequence Detector 101 (overlapping) | Mealy | Wp (k=1) | 10 | 48 | 9/9 |
| Sequence Detector 101 (overlapping) | Mealy | Random (n=20, L=10, seed=42) | 20 | 120 | 9/9 |
| Turnstile | Mealy | W (k=0) | 3 | 8 | 8/8 |
| Turnstile | Mealy | Wp (k=0) | 3 | 8 | 8/8 |
| Turnstile | Mealy | W (k=1) | 6 | 22 | 8/8 |
| Turnstile | Mealy | Wp (k=1) | 6 | 22 | 8/8 |
| Turnstile | Mealy | Random (n=20, L=10, seed=42) | 20 | 120 | 8/8 |
| Automatic Door Controller | Moore | W (k=0) | 9 | 24 | 7/8 |
| Automatic Door Controller | Moore | Wp (k=0) | 9 | 24 | 7/8 |
| Automatic Door Controller | Moore | W (k=1) | 27 | 99 | 8/8 |
| Automatic Door Controller | Moore | Wp (k=1) | 27 | 99 | 8/8 |
| Automatic Door Controller | Moore | Random (n=20, L=10, seed=42) | 20 | 110 | 8/8 |
| Keypad Lock (code 1-2) | Moore | W (k=0) | 4 | 13 | 7/8 |
| Keypad Lock (code 1-2) | Moore | Wp (k=0) | 4 | 13 | 7/8 |
| Keypad Lock (code 1-2) | Moore | W (k=1) | 8 | 34 | 8/8 |
| Keypad Lock (code 1-2) | Moore | Wp (k=1) | 8 | 34 | 8/8 |
| Keypad Lock (code 1-2) | Moore | Random (n=20, L=10, seed=42) | 20 | 120 | 8/8 |
| Traffic Light | Moore | W (k=0) | 4 | 9 | 7/8 |
| Traffic Light | Moore | Wp (k=0) | 4 | 9 | 7/8 |
| Traffic Light | Moore | W (k=1) | 8 | 26 | 8/8 |
| Traffic Light | Moore | Wp (k=1) | 8 | 26 | 8/8 |
| Traffic Light | Moore | Random (n=20, L=10, seed=42) | 20 | 120 | 8/8 |

### 4.3 Mutants missed at k = 0

3 mutants survived W and Wp at k = 0. All of them are `added_state` mutants with 1 extra state, which the k = 0 suites cannot reach by design. All three are detected at k = 1.

| ID | Controller | Category | Extra states | W (k=0) | Wp (k=0) | W (k=1) | Wp (k=1) |
|---|---|---|---:|---|---|---|---|
| M024 | Traffic Light | added_state | 1 | No | No | Yes | Yes |
| M046 | Automatic Door Controller | added_state | 1 | No | No | Yes | Yes |
| M047 | Keypad Lock (code 1-2) | added_state | 1 | No | No | Yes | Yes |

The full list of all 50 mutants with the detection result of every method is produced by `python -m app.conformance.run_evaluation ../examples --markdown`.

## 5. Extra-state bound (k) sensitivity (Talha)

W and Wp suite sizes for k = 0, 1 and 2. Both grow quickly with k. Wp is smaller than or equal to W; it is strictly smaller only for the Sequence Detector 101 in this set.

| Controller | Type | States (n) | k | W tests | W inputs | Wp tests | Wp inputs |
|---|---|---:|---:|---:|---:|---:|---:|
| Coffee Machine | Mealy | 3 | 0 | 7 | 22 | 7 | 22 |
| Coffee Machine | Mealy | 3 | 1 | 21 | 87 | 21 | 87 |
| Coffee Machine | Mealy | 3 | 2 | 63 | 324 | 63 | 324 |
| Sequence Detector 101 (overlapping) | Mealy | 3 | 0 | 8 | 30 | 6 | 23 |
| Sequence Detector 101 (overlapping) | Mealy | 3 | 1 | 16 | 76 | 10 | 48 |
| Sequence Detector 101 (overlapping) | Mealy | 3 | 2 | 32 | 184 | 20 | 117 |
| Turnstile | Mealy | 2 | 0 | 3 | 8 | 3 | 8 |
| Turnstile | Mealy | 2 | 1 | 6 | 22 | 6 | 22 |
| Turnstile | Mealy | 2 | 2 | 12 | 56 | 12 | 56 |
| Automatic Door Controller | Moore | 4 | 0 | 9 | 24 | 9 | 24 |
| Automatic Door Controller | Moore | 4 | 1 | 27 | 99 | 27 | 99 |
| Automatic Door Controller | Moore | 4 | 2 | 81 | 378 | 81 | 378 |
| Keypad Lock (code 1-2) | Moore | 3 | 0 | 4 | 13 | 4 | 13 |
| Keypad Lock (code 1-2) | Moore | 3 | 1 | 8 | 34 | 8 | 34 |
| Keypad Lock (code 1-2) | Moore | 3 | 2 | 16 | 84 | 16 | 84 |
| Traffic Light | Moore | 3 | 0 | 4 | 9 | 4 | 9 |
| Traffic Light | Moore | 3 | 1 | 8 | 26 | 8 | 26 |
| Traffic Light | Moore | 3 | 2 | 16 | 68 | 16 | 68 |

## 6. Expected traces vs simulator output (Qadeer + Minahil)

Expected outputs come from `examples/*/<name>.traces.json`. The Actual column was produced by running the same inputs through Minahil's `simulate_machine` (`fsm_core`, main at commit d520e96).

Result: all 18 traces match.

| Controller | Trace | Inputs | Expected outputs | Actual (simulator) | Match |
|---|---|---|---|---|---|
| Turnstile | T001 | coin, push | unlock, pass | unlock, pass | Yes |
| Turnstile | T002 | push, coin | blocked, unlock | blocked, unlock | Yes |
| Turnstile | T003 | coin, coin, push, push | unlock, refund, pass, blocked | unlock, refund, pass, blocked | Yes |
| Sequence Detector 101 | T001 | bit1, bit0, bit1 | no, no, yes | no, no, yes | Yes |
| Sequence Detector 101 | T002 | bit1, bit0, bit1, bit0, bit1 | no, no, yes, no, yes | no, no, yes, no, yes | Yes |
| Sequence Detector 101 | T003 | bit0, bit0, bit1, bit1, bit0 | no, no, no, no, no | no, no, no, no, no | Yes |
| Coffee Machine | T001 | coin, brew, take | accepted, brewing, serve | accepted, brewing, serve | Yes |
| Coffee Machine | T002 | brew, take, coin | need_coin, nothing, accepted | need_coin, nothing, accepted | Yes |
| Coffee Machine | T003 | coin, coin, brew, coin, take | accepted, refund, brewing, busy, serve | accepted, refund, brewing, busy, serve | Yes |
| Traffic Light | T001 | timer_done, timer_done, timer_done | go (initial), caution, stop, go | go (initial), caution, stop, go | Yes |
| Traffic Light | T002 | hold, timer_done, hold, timer_done | go (initial), go, caution, caution, stop | go (initial), go, caution, caution, stop | Yes |
| Traffic Light | T003 | timer_done, hold, hold, timer_done, timer_done | go (initial), caution, caution, caution, stop, go | go (initial), caution, caution, caution, stop, go | Yes |
| Automatic Door Controller | T001 | press, done, done, done | closed_idle (initial), opening, open_hold, closing, closed_idle | closed_idle (initial), opening, open_hold, closing, closed_idle | Yes |
| Automatic Door Controller | T002 | press, done, done, obstacle, done | closed_idle (initial), opening, open_hold, closing, opening, open_hold | closed_idle (initial), opening, open_hold, closing, opening, open_hold | Yes |
| Automatic Door Controller | T003 | done, obstacle, press, press, done | closed_idle (initial), closed_idle, closed_idle, opening, opening, open_hold | closed_idle (initial), closed_idle, closed_idle, opening, opening, open_hold | Yes |
| Keypad Lock | T001 | key1, key2, key1 | locked (initial), locked, unlocked, locked | locked (initial), locked, unlocked, locked | Yes |
| Keypad Lock | T002 | key2, key1, key1, key2 | locked (initial), locked, locked, locked, unlocked | locked (initial), locked, locked, locked, unlocked | Yes |
| Keypad Lock | T003 | key1, key2, key2, key1, key2 | locked (initial), locked, unlocked, locked, locked, unlocked | locked (initial), locked, unlocked, locked, locked, unlocked | Yes |

## 7. Screenshots (Qadeer + Rubab + Dawar)

All screenshots were taken from the running application (frontend on port 5173, backend on port 8000) and are stored in `docs/screenshots/`.

| # | What it shows | Machine | File |
|---|---|---|---|
| 1 | Editor with a Mealy controller drawn | Turnstile | `01_mealy_editor.png` |
| 2 | Editor with a Moore controller drawn | Traffic Light | `02_moore_editor.png` |
| 3 | Validation error (nondeterministic transition) | Turnstile with one extra transition | `03_validation_error.png` |
| 4 | Simulation result for `coin push` | Turnstile | `04_simulation.png` |
| 5 | Minimization result (States: 2 → 2) | Turnstile | `05_minimize.png` |
| 6 | Generated C code (switch style) | Turnstile (minimized) | `06_generated_c.png` |

![Mealy editor](screenshots/01_mealy_editor.png)

![Moore editor](screenshots/02_moore_editor.png)

![Validation error](screenshots/03_validation_error.png)

![Simulation](screenshots/04_simulation.png)

![Minimization](screenshots/05_minimize.png)

![Generated C code](screenshots/06_generated_c.png)
