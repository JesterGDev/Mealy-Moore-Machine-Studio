# `codegen` Module

**Owner:** Dawar Shaheer

## Intended Responsibilities

- Generate portable **C** state-machine implementations in **switch-based** style (`style="switch"`).
- Generate portable **C** state-machine implementations in **table-based** style (`style="table"`).
- Generate standalone **Python** state-machine implementations.
- Keep the generated C core suitable for both the desktop test harness (`backend/app/runtime/`) and an optional Arduino wrapper.

## Planned Public Functions (Target Sign-Off: 9 Dec 2026)

- `generate_c(machine, style="switch")`
- `generate_python(machine)`
