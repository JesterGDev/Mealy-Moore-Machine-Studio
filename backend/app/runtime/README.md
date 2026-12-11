# `runtime` Module

**Owner:** Dawar Shaheer

## Intended Responsibilities

- Compile and run generated **C** programs on the desktop host (using `gcc`/`clang` and a portable test wrapper, without requiring physical Arduino hardware).
- Execute generated **Python** FSM programs in an isolated runner.
- Reset the target machine to its `initial_state` before every test case.
- Collect execution outputs (including Moore `initial_output`) and report compile or runtime failures clearly.
- Compare generated-program outputs against reference outputs from `fsm_core`.

See [docs/c-runtime-protocol.md](../../../docs/c-runtime-protocol.md) for the draft execution and reset protocol.
