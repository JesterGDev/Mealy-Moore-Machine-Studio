"""Conformance test suite execution with per-test reset semantics."""

from __future__ import annotations

import importlib
from typing import Any, Callable

from app.fsm_core import FSMError, simulate_machine

from .errors import ConformanceError

SUPPORTED_TARGETS = ("reference", "python", "c_switch", "c_table")

# Type alias for a single-test execution callable:
# (machine, inputs) -> {"initial_output": str | None, "outputs": list[str]}
TestRunner = Callable[[dict[str, Any], list[str]], dict[str, Any]]


def run_test_suite(
    machine: dict[str, Any],
    tests: list[dict[str, Any]],
    target: str = "reference",
    runner: TestRunner | None = None,
) -> dict[str, Any]:
    """Execute ``tests`` against ``machine`` using ``target`` with per-test reset.

    Parameters
    ----------
    machine:
        Target FSM dictionary (either the reference machine or a mutant / IUT).
    tests:
        List of test case objects with ``id``, ``inputs``, and ``expected``
        (containing ``initial_output`` and ``outputs``).
    target:
        Execution backend: ``"reference"``, ``"python"``, ``"c_switch"``,
        or ``"c_table"``.
    runner:
        Optional custom callable ``(machine, inputs) -> {"initial_output", "outputs"}``
        used to inject a runtime adapter or mock in unit tests.

    Returns
    -------
    dict
        Matches ``POST /api/tests/run`` contract: ``passed``, ``failed``,
        ``results``, plus ``total`` and ``target``.
    """
    if not isinstance(target, str) or target not in SUPPORTED_TARGETS:
        raise ConformanceError(
            f"Unsupported execution target {target!r}. "
            f"Expected one of: {', '.join(SUPPORTED_TARGETS)}."
        )
    if not isinstance(tests, list):
        raise ConformanceError("'tests' must be a list of test case objects.")

    executor = runner if runner is not None else _resolve_executor(target)

    results: list[dict[str, Any]] = []
    passed_count = 0
    failed_count = 0

    for index, test in enumerate(tests, 1):
        if not isinstance(test, dict):
            raise ConformanceError(f"Test case #{index} must be a dict.")
        test_id = test.get("id", f"T{index:03d}")
        inputs = test.get("inputs")
        expected = test.get("expected")

        if not isinstance(inputs, list):
            raise ConformanceError(f"Test case '{test_id}' must have a list 'inputs'.")
        if not isinstance(expected, dict) or "outputs" not in expected:
            raise ConformanceError(
                f"Test case '{test_id}' must have an 'expected' dict with 'outputs'."
            )

        expected_norm = {
            "initial_output": expected.get("initial_output"),
            "outputs": list(expected["outputs"]),
        }

        try:
            # Each call resets the target machine to initial_state before running inputs.
            raw_actual = executor(machine, list(inputs))
            actual_norm = {
                "initial_output": raw_actual.get("initial_output"),
                "outputs": list(raw_actual["outputs"]),
            }
            is_pass = actual_norm == expected_norm
            error_msg = None
        except (FSMError, ConformanceError, RuntimeError, ValueError) as exc:
            actual_norm = None
            is_pass = False
            error_msg = str(exc)

        if is_pass:
            passed_count += 1
        else:
            failed_count += 1

        results.append(
            {
                "id": test_id,
                "inputs": list(inputs),
                "passed": is_pass,
                "expected": expected_norm,
                "actual": actual_norm,
                "error": error_msg,
            }
        )

    return {
        "target": target,
        "total": len(results),
        "passed": passed_count,
        "failed": failed_count,
        "results": results,
    }


def _reference_executor(machine: dict[str, Any], inputs: list[str]) -> dict[str, Any]:
    """Execute a single test case on the reference simulator (always resets to initial_state)."""
    sim = simulate_machine(machine, inputs)
    return {
        "initial_output": sim["initial_output"],
        "outputs": list(sim["outputs"]),
    }


def _resolve_executor(target: str) -> TestRunner:
    """Return the execution function for ``target``."""
    if target == "reference":
        return _reference_executor

    # Attempt to connect to Dawar's runtime package when available.
    try:
        runtime_mod = importlib.import_module("app.runtime")
    except ModuleNotFoundError as exc:
        raise ConformanceError(
            f"Execution target '{target}' requires 'app.runtime', which is not yet available."
        ) from exc

    # Support standard runtime entry points if Dawar exports them.
    run_single = getattr(runtime_mod, "run_single_test", None)
    if callable(run_single):
        return lambda m, ins: run_single(m, ins, target=target)

    run_generated = getattr(runtime_mod, "execute_target", None)
    if callable(run_generated):
        return lambda m, ins: run_generated(m, ins, target=target)

    raise ConformanceError(
        f"Execution target '{target}' is not yet wired in 'app.runtime' "
        "(expected 'run_single_test' or 'execute_target'). "
        "Use target='reference' or pass a custom 'runner' callable."
    )
