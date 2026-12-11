# `fsm_core` Module

**Owner:** Minahil Saeed

## Intended Responsibilities

- Internal FSM data structures for Mealy and Moore finite-state machines.
- Structural, determinism, and completeness validation (without silently inventing missing transitions).
- Input-sequence simulation following the shared Mealy/Moore output convention (`docs/fsm-json-schema.md`).
- Mealy ↔ Moore conversion preserving observable behavior.
- State minimization using partition refinement, reporting state counts before and after.
- Synchronous composition of compatible FSMs (or clear incompatibility errors).

## Planned Public Functions (Target Sign-Off: 9 Dec 2026)

- `validate_machine(machine)`
- `simulate_machine(machine, inputs)`
- `minimize_machine(machine)`
- `convert_machine(machine, target_type)`
- `compose_machines(machine_a, machine_b)`
