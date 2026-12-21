# Controller Examples

Six example controllers (3 Mealy, 3 Moore) used for validation, simulation, minimization, code generation and conformance testing. Each machine is complete and deterministic, and each has a JSON file plus a `.traces.json` file with expected input/output traces.

Output convention for traces: **Mealy** outputs belong to transitions, so there is one output per input. **Moore** outputs belong to states, so the initial state's output is listed first (marked *initial*), followed by the output of each reached state.

| # | Controller | Type | States | Transitions | File |
|---|---|---|---|---|---|
| 1 | Turnstile | Mealy | 2 | 4 | `examples/mealy/turnstile.json` |
| 2 | Sequence Detector 101 | Mealy | 3 | 6 | `examples/mealy/sequence_detector_101.json` |
| 3 | Coffee Machine | Mealy | 3 | 9 | `examples/mealy/coffee_machine.json` |
| 4 | Traffic Light | Moore | 3 | 6 | `examples/moore/traffic_light.json` |
| 5 | Automatic Door Controller | Moore | 4 | 12 | `examples/moore/door_controller.json` |
| 6 | Keypad Lock, code 1-2 | Moore | 3 | 6 | `examples/moore/keypad_lock.json` |

## 1. Turnstile (Mealy)

**Purpose:** A coin-operated gate such as a metro entrance. A coin unlocks the gate, and pushing through locks it again. Pushing while locked is blocked, and inserting a coin while already unlocked is refunded.

**Why this example:** Output depends on the transition, e.g. the same input `push` gives `blocked` in Locked but `pass` in Unlocked, which shows clearly why this is a Mealy machine.

**Inputs:** `coin`, `push`  
**Outputs:** `unlock`, `blocked`, `refund`, `pass`  
**Initial state:** S0 (Locked)

### State diagram

```mermaid
stateDiagram-v2
    state "Locked" as S0
    state "Unlocked" as S1
    [*] --> S0
    S0 --> S1: coin / unlock
    S0 --> S0: push / blocked
    S1 --> S1: coin / refund
    S1 --> S0: push / pass
```

### Transition table

| State | `coin` | `push` |
|---|---|---|
| S0 (Locked) | S1 / `unlock` | S0 / `blocked` |
| S1 (Unlocked) | S1 / `refund` | S0 / `pass` |

### Expected traces

| ID | Inputs | Expected outputs |
|---|---|---|
| T001 | coin, push | unlock, pass |
| T002 | push, coin | blocked, unlock |
| T003 | coin, coin, push, push | unlock, refund, pass, blocked |

## 2. Sequence Detector 101 (Mealy)

**Purpose:** Reads a stream of bits and outputs `yes` exactly when the last three bits were 1, 0, 1. Overlapping matches count, so the input 10101 produces two detections.

**Why this example:** Classic Mealy example: the `yes` output is attached to the transition that completes the pattern.

**Inputs:** `bit0`, `bit1`  
**Outputs:** `no`, `yes`  
**Initial state:** S0 (Start)

### State diagram

```mermaid
stateDiagram-v2
    state "Start" as S0
    state "Seen 1" as S1
    state "Seen 10" as S2
    [*] --> S0
    S0 --> S0: bit0 / no
    S0 --> S1: bit1 / no
    S1 --> S2: bit0 / no
    S1 --> S1: bit1 / no
    S2 --> S0: bit0 / no
    S2 --> S1: bit1 / yes
```

### Transition table

| State | `bit0` | `bit1` |
|---|---|---|
| S0 (Start) | S0 / `no` | S1 / `no` |
| S1 (Seen 1) | S2 / `no` | S1 / `no` |
| S2 (Seen 10) | S0 / `no` | S1 / `yes` |

### Expected traces

| ID | Inputs | Expected outputs |
|---|---|---|
| T001 | bit1, bit0, bit1 | no, no, yes |
| T002 | bit1, bit0, bit1, bit0, bit1 | no, no, yes, no, yes |
| T003 | bit0, bit0, bit1, bit1, bit0 | no, no, no, no, no |

## 3. Coffee Machine (Mealy)

**Purpose:** A simple coffee machine. The user inserts a coin, presses brew, and takes the cup. Brewing without paying asks for a coin, extra coins are refunded, and the machine is busy until the cup is taken.

**Why this example:** Has the largest alphabet of the Mealy set (3 inputs, 7 outputs), so it tests the output handling of generated code well.

**Inputs:** `coin`, `brew`, `take`  
**Outputs:** `accepted`, `need_coin`, `nothing`, `refund`, `brewing`, `busy`, `serve`  
**Initial state:** S0 (Idle)

### State diagram

```mermaid
stateDiagram-v2
    state "Idle" as S0
    state "Paid" as S1
    state "Ready" as S2
    [*] --> S0
    S0 --> S1: coin / accepted
    S0 --> S0: brew / need_coin
    S0 --> S0: take / nothing
    S1 --> S1: coin / refund
    S1 --> S2: brew / brewing
    S1 --> S1: take / nothing
    S2 --> S2: coin / busy
    S2 --> S2: brew / busy
    S2 --> S0: take / serve
```

### Transition table

| State | `coin` | `brew` | `take` |
|---|---|---|---|
| S0 (Idle) | S1 / `accepted` | S0 / `need_coin` | S0 / `nothing` |
| S1 (Paid) | S1 / `refund` | S2 / `brewing` | S1 / `nothing` |
| S2 (Ready) | S2 / `busy` | S2 / `busy` | S0 / `serve` |

### Expected traces

| ID | Inputs | Expected outputs |
|---|---|---|
| T001 | coin, brew, take | accepted, brewing, serve |
| T002 | brew, take, coin | need_coin, nothing, accepted |
| T003 | coin, coin, brew, coin, take | accepted, refund, brewing, busy, serve |

## 4. Traffic Light (Moore)

**Purpose:** A three-phase traffic light. Each time the timer finishes the light moves Green to Yellow to Red and back to Green. While the timer is still running (`hold`) the light stays as it is.

**Why this example:** Output depends only on the current state: Green shows `go`, Yellow shows `caution`, Red shows `stop`.

**Inputs:** `hold`, `timer_done`  
**Outputs:** `go`, `caution`, `stop`  
**Initial state:** S0 (Green)

### State diagram

```mermaid
stateDiagram-v2
    state "Green\n[go]" as S0
    state "Yellow\n[caution]" as S1
    state "Red\n[stop]" as S2
    [*] --> S0
    S0 --> S0: hold
    S0 --> S1: timer_done
    S1 --> S1: hold
    S1 --> S2: timer_done
    S2 --> S2: hold
    S2 --> S0: timer_done
```

### Transition table

| State | Output | `hold` | `timer_done` |
|---|---|---|---|
| S0 (Green) | `go` | S0 | S1 |
| S1 (Yellow) | `caution` | S1 | S2 |
| S2 (Red) | `stop` | S2 | S0 |

### Expected traces

| ID | Inputs | Expected outputs |
|---|---|---|
| T001 | timer_done, timer_done, timer_done | go (initial), caution, stop, go |
| T002 | hold, timer_done, hold, timer_done | go (initial), go, caution, caution, stop |
| T003 | timer_done, hold, hold, timer_done, timer_done | go (initial), caution, caution, caution, stop, go |

## 5. Automatic Door Controller (Moore)

**Purpose:** An automatic door. Pressing the button opens the door, it stays open, then closes. If an obstacle is detected while the door is closing, it opens again.

**Why this example:** Four states with a distinct output each. It is the biggest machine in the set (12 transitions), which makes it a good test for W/Wp suites.

**Inputs:** `press`, `done`, `obstacle`  
**Outputs:** `closed_idle`, `opening`, `open_hold`, `closing`  
**Initial state:** S0 (Closed)

### State diagram

```mermaid
stateDiagram-v2
    state "Closed\n[closed_idle]" as S0
    state "Opening\n[opening]" as S1
    state "Open\n[open_hold]" as S2
    state "Closing\n[closing]" as S3
    [*] --> S0
    S0 --> S1: press
    S0 --> S0: done
    S0 --> S0: obstacle
    S1 --> S1: press
    S1 --> S2: done
    S1 --> S1: obstacle
    S2 --> S2: press
    S2 --> S3: done
    S2 --> S2: obstacle
    S3 --> S1: press
    S3 --> S0: done
    S3 --> S1: obstacle
```

### Transition table

| State | Output | `press` | `done` | `obstacle` |
|---|---|---|---|---|
| S0 (Closed) | `closed_idle` | S1 | S0 | S0 |
| S1 (Opening) | `opening` | S1 | S2 | S1 |
| S2 (Open) | `open_hold` | S2 | S3 | S2 |
| S3 (Closing) | `closing` | S1 | S0 | S1 |

### Expected traces

| ID | Inputs | Expected outputs |
|---|---|---|
| T001 | press, done, done, done | closed_idle (initial), opening, open_hold, closing, closed_idle |
| T002 | press, done, done, obstacle, done | closed_idle (initial), opening, open_hold, closing, opening, open_hold |
| T003 | done, obstacle, press, press, done | closed_idle (initial), closed_idle, closed_idle, opening, opening, open_hold |

## 6. Keypad Lock, code 1-2 (Moore)

**Purpose:** A door lock that unlocks when the keys `1` then `2` are pressed in order. Any wrong key goes back toward the start. The lock closes again on the next key press after unlocking.

**Why this example:** Two states (Locked, Got 1) share the output `locked` but are still distinguishable by later behaviour, so this checks that minimization does not merge them wrongly.

**Inputs:** `key1`, `key2`  
**Outputs:** `locked`, `unlocked`  
**Initial state:** S0 (Locked)

### State diagram

```mermaid
stateDiagram-v2
    state "Locked\n[locked]" as S0
    state "Got 1\n[locked]" as S1
    state "Unlocked\n[unlocked]" as S2
    [*] --> S0
    S0 --> S1: key1
    S0 --> S0: key2
    S1 --> S1: key1
    S1 --> S2: key2
    S2 --> S0: key1
    S2 --> S0: key2
```

### Transition table

| State | Output | `key1` | `key2` |
|---|---|---|---|
| S0 (Locked) | `locked` | S1 | S0 |
| S1 (Got 1) | `locked` | S1 | S2 |
| S2 (Unlocked) | `unlocked` | S0 | S0 |

### Expected traces

| ID | Inputs | Expected outputs |
|---|---|---|
| T001 | key1, key2, key1 | locked (initial), locked, unlocked, locked |
| T002 | key2, key1, key1, key2 | locked (initial), locked, locked, locked, unlocked |
| T003 | key1, key2, key2, key1, key2 | locked (initial), locked, unlocked, locked, locked, unlocked |
