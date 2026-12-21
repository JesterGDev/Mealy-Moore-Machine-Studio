# `conformance` Module

**Owner:** Talha Khan  
**Location:** `backend/app/conformance/`  
**Dependencies:** Pure Python 3 standard library + `app.fsm_core` (no third-party packages required).

Implements formal FSM conformance test generation (**W-method**, **Wp-method**), reproducible **seeded random testing**, per-test-reset test suite execution, and **mutation testing** (50 distinct, executable, non-equivalent mutants) for both Mealy and Moore machines.

---

## Public Interface

Import from the package root (`cd backend`, or add `backend/` to `PYTHONPATH`):

```python
from app.conformance import (
    generate_tests,
    run_test_suite,
    generate_mutants,
    build_fifty_mutant_benchmark,
    are_machines_equivalent,
    evaluate_mutants,
    run_extra_state_experiment,
    run_full_evaluation,
    ConformanceError,
)
```

| Function | Signature | Purpose |
| --- | --- | --- |
| `generate_tests` | `(machine: dict, method: str, options: dict \| None = None) -> dict` | Generates a W, Wp, or seeded random test suite with reference expected outputs from `app.fsm_core.simulate_machine`. |
| `run_test_suite` | `(machine: dict, tests: list[dict], target: str = "reference", runner=None) -> dict` | Runs tests with per-test reset to `initial_state` and compares actual vs. expected outputs (including Moore `initial_output`). |
| `generate_mutants` | `(machine: dict, max_mutants: int \| None = None, ...) -> list[dict]` | Generates distinct, valid, complete, non-equivalent mutants across four fault categories. |
| `build_fifty_mutant_benchmark` | `(machines: list[dict], total_mutants: int = 50) -> list[dict]` | Builds 50 distinct executable mutants (`M001`–`M050`) balanced across the controller examples. |
| `evaluate_mutants` | `(reference_machine: dict, mutants: list[dict], methods=None) -> dict` | Runs W, Wp, and random suites against mutants and reports detection/survival counts and suite sizes. |
| `run_extra_state_experiment` | `(machine: dict, bounds=(0, 1, 2)) -> list[dict]` | Measures W and Wp suite sizes and total input lengths across extra-state bounds `k`. |
| `run_full_evaluation` | `(examples_dir, seed=42, ...) -> dict` | Runs the complete 6-controller, 50-mutant, and extra-state-bound evaluation. |

### Error Handling

All validation or precondition failures raise `ConformanceError` (a `ValueError` subclass) with:
- `err.message`: a single readable sentence explaining the problem.
- `err.errors`: a list of all detected issues.

FastAPI routes in `backend/app/api/` can catch `ConformanceError` and return HTTP `400`/`422` with `{"detail": err.message}`.

---

## Preconditions and Documented Assumptions (Team Plan Section 4.6)

`generate_tests` **never** silently generates W or Wp suites for ineligible machines:

1. **W-method (`method="w"`):**
   - Reference FSM must be structurally valid, deterministic, complete, and minimal (all states reachable and pairwise distinguishable).
   - User provides non-negative integer `extra_states` ($k \ge 0$, default `0`); the implementation under test (IUT) is assumed to have at most $n + k$ states.
   - Suite construction: $T_W(k) = \text{prefix\_reduce}(P \cdot \Sigma^{\le k} \cdot W)$, where $P$ is the transition cover and $W$ is the characterization set from `app.fsm_core.get_test_helpers`.
   - Every test case assumes a reliable reset to `initial_state`.
2. **Wp-method (`method="wp"`):**
   - Same reference-machine preconditions and extra-state bound $k$ as the W-method.
   - Phase 1 (state identification): $T_1 = S \cdot \Sigma^{\le k} \cdot W$ using the state cover $S$.
   - Phase 2 (transition verification): $T_2 = \bigcup_{r \in P \setminus S,\; z \in \Sigma^{\le k}} \{ r \cdot z \} \cdot W_{\delta^*(q_0, r \cdot z)}$ using per-state identification sets $W_q \subseteq W$.
   - Combined suite: $T_{Wp}(k) = \text{prefix\_reduce}(T_1 \cup T_2)$, guaranteeing $|T_{Wp}(k)| \le |T_W(k)|$ with identical fault-detection power within bound $k$.
3. **Random testing (`method="random"`):**
   - Reference FSM must be valid, deterministic, and complete.
   - Options: `num_tests` (default `20`), `min_length` (default `1`), `max_length` (default `10`), `seed` (default `42`).
   - Uses an isolated `random.Random(seed)` instance and records `seed` in both `options` and `metadata` for exact reproducibility.
   - Offered as a baseline without formal completeness guarantees; also usable on non-minimal complete machines.

---

## Sample Usage and Output

```python
import json
from pathlib import Path
from app.conformance import generate_tests, run_test_suite

machine = json.loads(Path("../examples/mealy/simple_vending_machine.json").read_text())

suite = generate_tests(machine, method="wp", options={"extra_states": 0})
# {
#   "tests": [
#     {"id": "T001", "inputs": ["select", "select"], "expected": {"initial_output": None, "outputs": ["wait", "wait"]}},
#     {"id": "T002", "inputs": ["coin", "coin", "select"], "expected": {"initial_output": None, "outputs": ["ready", "ready", "dispense"]}},
#     {"id": "T003", "inputs": ["coin", "select", "select"], "expected": {"initial_output": None, "outputs": ["ready", "dispense", "wait"]}},
#   ],
#   "total_tests": 3,
#   "warnings": [],
#   "method": "wp",
#   "options": {"extra_states": 0},
#   "metadata": { ... }
# }

result = run_test_suite(machine, suite["tests"], target="reference")
# {"target": "reference", "total": 3, "passed": 3, "failed": 0, "results": [...]}
```

---

## Running Tests and Evaluation

From the `backend/` directory:

```bash
# Run unit tests (17 tests; works with standard unittest or pytest)
python -m unittest discover -s app/conformance/tests -v

# Run the 6-controller, 50-mutant, and extra-state-bound evaluation
python -m app.conformance.run_evaluation ../examples

# Print Markdown tables (for Qadeer's evaluation documentation)
python -m app.conformance.run_evaluation ../examples --markdown

# Save full structured JSON report
python -m app.conformance.run_evaluation ../examples --json conformance_report.json
```

---

## Measured Evaluation Results (6 Controllers, 50 Distinct Mutants)

Measured directly using `python -m app.conformance.run_evaluation ../examples --markdown` across all six controller examples (`coffee_machine`, `sequence_detector_101`, `turnstile`, `door_controller`, `keypad_lock`, `traffic_light`). All 50 mutants (`M001`–`M050`) are structurally valid, deterministic, complete, unique, and provably non-equivalent to their reference machines, spanning `wrong_output`, `wrong_next_state`, `wrong_initial_state`, and `added_state` (1 extra state).

### Aggregate Method Comparison

| Method | Total Tests | Total Input Length | Detected | Survived | Detection Rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| W (k=0) | 35 | 106 | 47/50 | 3 | 94.00% |
| Wp (k=0) | 33 | 99 | 47/50 | 3 | 94.00% |
| W (k=1) | 86 | 344 | 50/50 | 0 | 100.00% |
| Wp (k=1) | 80 | 316 | 50/50 | 0 | 100.00% |
| Random (n=20, L=10, seed=42) | 120 | 700 | 50/50 | 0 | 100.00% |

Key observations:
- The 3 mutants surviving at $k = 0$ (`M024`, `M046`, `M047`) are all `added_state` mutants with $n + 1$ states. Raising the bound to $k = 1$ detects **50/50 (100%)** for both W and Wp.
- Wp achieves the exact same fault detection as W with fewer tests and fewer total inputs (notably reducing `Sequence Detector 101` by 36.8% at $k=1$ and 36.4% at $k=2$).
- Random testing requires 700 total inputs (more than $2\times$ the input cost of `Wp (k=1)`) without a formal completeness guarantee.

### Extra-State Bound Sensitivity (W vs. Wp)

| Controller | Type | States ($n$) | Bound ($k$) | W Tests | W Inputs | Wp Tests | Wp Inputs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coffee Machine | mealy | 3 | 0 | 7 | 22 | 7 | 22 |
| Coffee Machine | mealy | 3 | 1 | 21 | 87 | 21 | 87 |
| Coffee Machine | mealy | 3 | 2 | 63 | 324 | 63 | 324 |
| Sequence Detector 101 (overlapping) | mealy | 3 | 0 | 8 | 30 | 6 | 23 |
| Sequence Detector 101 (overlapping) | mealy | 3 | 1 | 16 | 76 | 10 | 48 |
| Sequence Detector 101 (overlapping) | mealy | 3 | 2 | 32 | 184 | 20 | 117 |
| Turnstile | mealy | 2 | 0 | 3 | 8 | 3 | 8 |
| Turnstile | mealy | 2 | 1 | 6 | 22 | 6 | 22 |
| Turnstile | mealy | 2 | 2 | 12 | 56 | 12 | 56 |
| Automatic Door Controller | moore | 4 | 0 | 9 | 24 | 9 | 24 |
| Automatic Door Controller | moore | 4 | 1 | 27 | 99 | 27 | 99 |
| Automatic Door Controller | moore | 4 | 2 | 81 | 378 | 81 | 378 |
| Keypad Lock (code 1-2) | moore | 3 | 0 | 4 | 13 | 4 | 13 |
| Keypad Lock (code 1-2) | moore | 3 | 1 | 8 | 34 | 8 | 34 |
| Keypad Lock (code 1-2) | moore | 3 | 2 | 16 | 84 | 16 | 84 |
| Traffic Light | moore | 3 | 0 | 4 | 9 | 4 | 9 |
| Traffic Light | moore | 3 | 1 | 8 | 26 | 8 | 26 |
| Traffic Light | moore | 3 | 2 | 16 | 68 | 16 | 68 |

---

## Known Limitations & Integration Notes

- **C/Python Runtime Integration (`target="c_switch"`, `"c_table"`, `"python"`):** `run_test_suite` dynamically looks up `app.runtime.run_single_test` (or `app.runtime.execute_target`) when Dawar's `backend/app/runtime/` module is implemented, and also accepts a custom `runner` callable for direct integration/testing. Until `app.runtime` is populated, requesting a C/Python target without a custom `runner` raises a clear `ConformanceError` instead of fabricating results.
- **Extra-state growth:** Both W and Wp grow exponentially with `extra_states` ($O(|\Sigma|^k)$), which is an inherent property of formal conformance testing and is quantified in the sensitivity table above.
