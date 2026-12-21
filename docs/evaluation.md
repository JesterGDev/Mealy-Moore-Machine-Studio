# Evaluation (DRAFT)

> **Rule:** only measured results go into these tables. Cells marked **pending** are waiting for the module owner's real output. Nothing here is estimated.

Status key: **filled** = value available now; **pending (owner)** = waiting for that person's results.

## 1. Original vs minimized state counts (Minahil + Qadeer)

Original counts come from the JSON files. Minimized counts were worked out by hand with partition refinement and **must be re-checked against Minahil's minimizer** before submission.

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

Pending (Minahil): needs the output of the Mealy ↔ Moore converter run on each controller.

| Controller | Original type | States (original) | Transitions (original) | States (converted) | Transitions (converted) |
|---|---|---|---|---|---|
| Turnstile | Mealy | 2 | 4 | pending (Minahil) | pending (Minahil) |
| Sequence Detector 101 | Mealy | 3 | 6 | pending (Minahil) | pending (Minahil) |
| Coffee Machine | Mealy | 3 | 9 | pending (Minahil) | pending (Minahil) |
| Traffic Light | Moore | 3 | 6 | pending (Minahil) | pending (Minahil) |
| Automatic Door Controller | Moore | 4 | 12 | pending (Minahil) | pending (Minahil) |
| Keypad Lock | Moore | 3 | 6 | pending (Minahil) | pending (Minahil) |

## 3. Switch-based vs table-based C code (Dawar)

Pending (Dawar): needs `app.runtime` and the C generators. Same test inputs must be used for both.

| Controller | Switch: code size | Table: code size | Switch: run time | Table: run time |
|---|---|---|---|---|
| Turnstile | pending (Dawar) | pending (Dawar) | pending (Dawar) | pending (Dawar) |
| Sequence Detector 101 | pending (Dawar) | pending (Dawar) | pending (Dawar) | pending (Dawar) |
| Coffee Machine | pending (Dawar) | pending (Dawar) | pending (Dawar) | pending (Dawar) |
| Traffic Light | pending (Dawar) | pending (Dawar) | pending (Dawar) | pending (Dawar) |
| Automatic Door Controller | pending (Dawar) | pending (Dawar) | pending (Dawar) | pending (Dawar) |
| Keypad Lock | pending (Dawar) | pending (Dawar) | pending (Dawar) | pending (Dawar) |

## 4. W-method vs Wp-method vs random testing (Talha)

### 4.1 Summary received from Talha (50 mutants over the six controllers)

| Extra-state bound | W-method | Wp-method | Random |
|---|---|---|---|
| k = 0 | 47 / 50 detected | 47 / 50 detected | pending (Talha) |
| k = 1 | 50 / 50 detected | 50 / 50 detected | 50 / 50 detected |

Also reported: Wp used **316** inputs and random testing used **700** inputs. It is **not yet confirmed** whether these are total input length or number of tests, whether they are per controller or for all six, and for which k. Ask Talha before using them.

### 4.2 Per-controller results

Pending (Talha): the full tables file.

| Controller | Method | Suite size (tests) | Total input length | Mutants detected |
|---|---|---|---|---|
| Turnstile | W | pending (Talha) | pending (Talha) | pending (Talha) |
| Turnstile | Wp | pending (Talha) | pending (Talha) | pending (Talha) |
| Turnstile | Random | pending (Talha) | pending (Talha) | pending (Talha) |
| Sequence Detector 101 | W | pending (Talha) | pending (Talha) | pending (Talha) |
| Sequence Detector 101 | Wp | pending (Talha) | pending (Talha) | pending (Talha) |
| Sequence Detector 101 | Random | pending (Talha) | pending (Talha) | pending (Talha) |
| Coffee Machine | W | pending (Talha) | pending (Talha) | pending (Talha) |
| Coffee Machine | Wp | pending (Talha) | pending (Talha) | pending (Talha) |
| Coffee Machine | Random | pending (Talha) | pending (Talha) | pending (Talha) |
| Traffic Light | W | pending (Talha) | pending (Talha) | pending (Talha) |
| Traffic Light | Wp | pending (Talha) | pending (Talha) | pending (Talha) |
| Traffic Light | Random | pending (Talha) | pending (Talha) | pending (Talha) |
| Automatic Door Controller | W | pending (Talha) | pending (Talha) | pending (Talha) |
| Automatic Door Controller | Wp | pending (Talha) | pending (Talha) | pending (Talha) |
| Automatic Door Controller | Random | pending (Talha) | pending (Talha) | pending (Talha) |
| Keypad Lock | W | pending (Talha) | pending (Talha) | pending (Talha) |
| Keypad Lock | Wp | pending (Talha) | pending (Talha) | pending (Talha) |
| Keypad Lock | Random | pending (Talha) | pending (Talha) | pending (Talha) |

### 4.3 Mutants missed at k = 0

3 mutants were missed by W and Wp at k = 0. Pending (Talha): which mutants these are and why they were missed (for example, they may need extra states in the implementation).

## 5. Extra-state bound (k) sensitivity (Talha)

Pending (Talha): results for each k value tried. So far only k = 0 and k = 1 are known (see 4.1).

## 6. Expected traces vs simulator output (Qadeer + Minahil)

Expected outputs come from `examples/*/<name>.traces.json`. The Actual column is filled by running the same inputs through Minahil's simulator.

| Controller | Trace | Inputs | Expected outputs | Actual (simulator) | Match |
|---|---|---|---|---|---|
| Turnstile | T001 | coin, push | unlock, pass | pending (Minahil) | pending |
| Turnstile | T002 | push, coin | blocked, unlock | pending (Minahil) | pending |
| Turnstile | T003 | coin, coin, push, push | unlock, refund, pass, blocked | pending (Minahil) | pending |
| Sequence Detector 101 | T001 | bit1, bit0, bit1 | no, no, yes | pending (Minahil) | pending |
| Sequence Detector 101 | T002 | bit1, bit0, bit1, bit0, bit1 | no, no, yes, no, yes | pending (Minahil) | pending |
| Sequence Detector 101 | T003 | bit0, bit0, bit1, bit1, bit0 | no, no, no, no, no | pending (Minahil) | pending |
| Coffee Machine | T001 | coin, brew, take | accepted, brewing, serve | pending (Minahil) | pending |
| Coffee Machine | T002 | brew, take, coin | need_coin, nothing, accepted | pending (Minahil) | pending |
| Coffee Machine | T003 | coin, coin, brew, coin, take | accepted, refund, brewing, busy, serve | pending (Minahil) | pending |
| Traffic Light | T001 | timer_done, timer_done, timer_done | go (initial), caution, stop, go | pending (Minahil) | pending |
| Traffic Light | T002 | hold, timer_done, hold, timer_done | go (initial), go, caution, caution, stop | pending (Minahil) | pending |
| Traffic Light | T003 | timer_done, hold, hold, timer_done, timer_done | go (initial), caution, caution, caution, stop, go | pending (Minahil) | pending |
| Automatic Door Controller | T001 | press, done, done, done | closed_idle (initial), opening, open_hold, closing, closed_idle | pending (Minahil) | pending |
| Automatic Door Controller | T002 | press, done, done, obstacle, done | closed_idle (initial), opening, open_hold, closing, opening, open_hold | pending (Minahil) | pending |
| Automatic Door Controller | T003 | done, obstacle, press, press, done | closed_idle (initial), closed_idle, closed_idle, opening, opening, open_hold | pending (Minahil) | pending |
| Keypad Lock | T001 | key1, key2, key1 | locked (initial), locked, unlocked, locked | pending (Minahil) | pending |
| Keypad Lock | T002 | key2, key1, key1, key2 | locked (initial), locked, locked, locked, unlocked | pending (Minahil) | pending |
| Keypad Lock | T003 | key1, key2, key2, key1, key2 | locked (initial), locked, unlocked, locked, locked, unlocked | pending (Minahil) | pending |

## 7. Screenshots (Qadeer + Rubab + Dawar)

Pending: take these from the working application, not from mock-ups.

| # | What to capture | Status |
|---|---|---|
| 1 | Editor with a Mealy controller drawn | pending (Rubab) |
| 2 | Editor with a Moore controller drawn | pending (Rubab) |
| 3 | Validation error message | pending |
| 4 | Simulation result | pending |
| 5 | Minimization result (before/after) | pending |
| 6 | Generated C code | pending (Dawar) |
| 7 | Conformance test result | pending (Talha) |
