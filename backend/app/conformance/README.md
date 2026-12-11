# `conformance` Module

**Owner:** Talha Khan

## Intended Responsibilities

- **W-method** conformance test suite generation (checking preconditions: complete, deterministic, minimized reference machine, and extra-state bound `m`).
- **Wp-method** conformance test suite generation with documented assumptions.
- **Random testing** baseline with an explicit recorded random seed for reproducibility.
- **Mutant generation and testing**: 50 distinct, executable faulty implementations with recorded fault categories (e.g., wrong output, wrong next state, added state) and detection comparisons across W, Wp, and random suites.

## Planned Public Functions (Target Sign-Off: 9 Dec 2026)

- `generate_tests(machine, method, options=None)`
- `run_test_suite(machine, tests, target="reference")`

## Precondition Rule

Never silently generate W or Wp suites without checking eligibility. If the input machine is not complete, deterministic, and minimized, return explicit warnings/errors as described in Section 4.6 of `Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx`.
