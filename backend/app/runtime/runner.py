"""Desktop runtime harness for generated FSM programs.

Compiles generated C (gcc/clang) and executes it over a small JSON-lines stdio
protocol. Also executes generated Python modules. Each test case is run with a
fresh reset to initial_state.
"""
from __future__ import annotations

import atexit
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from app.codegen import generate_c, generate_python
from app.fsm_core import FSMError, simulate_machine, validate_machine

DEFAULT_TIMEOUT = 10  # seconds
SUPPORTED_TARGETS = ("reference", "python", "c_switch", "c_table")

# Cache compiled C executables by source hash so conformance suites (which invoke
# run_single_test once per test case) do not recompile for every test.
_CACHE_DIR = Path(tempfile.mkdtemp(prefix="fsm_cache_"))
_COMPILED: dict[str, Path] = {}
atexit.register(lambda: shutil.rmtree(_CACHE_DIR, ignore_errors=True))


def _find_c_compiler() -> str | None:
    for name in ("gcc", "clang", "cc"):
        path = shutil.which(name)
        if path:
            return path
    return None


def _normalize_expected(expected: dict[str, Any]) -> dict[str, Any]:
    # tolerate either {initial_output, outputs} or full sim result
    return {
        "initial_output": expected.get("initial_output"),
        "outputs": list(expected.get("outputs", [])),
    }


def run_reference(machine: dict[str, Any], tests: list[dict[str, Any]]) -> dict[str, Any]:
    """Run tests against the reference simulator (fsm_core)."""
    report = validate_machine(machine)
    if not report["valid"]:
        errors = report["errors"]
        raise FSMError(f"Invalid machine: {errors[0]}", errors)
    results = []
    passed = failed = 0
    for case in tests:
        cid = case.get("id")
        inputs = case.get("inputs", [])
        expected = _normalize_expected(case.get("expected", {}))
        try:
            actual_full = simulate_machine(machine, inputs)
            actual = {"initial_output": actual_full["initial_output"], "outputs": actual_full["outputs"]}
            ok = actual == expected
            err = None
        except Exception as e:  # noqa: BLE001
            actual = None
            ok = False
            err = str(e)
        if ok:
            passed += 1
        else:
            failed += 1
        results.append({"id": cid, "passed": ok, "expected": expected, "actual": actual, "error": err})
    return {"passed": passed, "failed": failed, "total": len(tests), "results": results}


def run_generated_python(machine: dict[str, Any], code: str, tests: list[dict[str, Any]], timeout: int = DEFAULT_TIMEOUT) -> dict[str, Any]:
    """Execute a generated Python FSM module against tests.

    We import/use it by running it as a script per suite for isolation, feeding
    inputs as JSON on stdin. Simpler and safe enough for local harness.
    """
    report = validate_machine(machine)
    if not report["valid"]:
        raise FSMError(f"Invalid machine: {report['errors'][0]}", report["errors"])
    results = []
    passed = failed = 0
    with tempfile.TemporaryDirectory(prefix="fsm_py_") as td:
        mod_path = Path(td) / "fsm_generated.py"
        mod_path.write_text(code, encoding="utf-8")
        for case in tests:
            cid = case.get("id")
            inputs = case.get("inputs", [])
            expected = _normalize_expected(case.get("expected", {}))
            try:
                proc = subprocess.run(
                    ["python3", str(mod_path)],
                    input=json.dumps({"inputs": inputs}),
                    text=True,
                    capture_output=True,
                    timeout=timeout,
                )
                if proc.returncode != 0:
                    raise RuntimeError((proc.stderr or proc.stdout or "python runtime error").strip())
                actual_full = json.loads(proc.stdout.strip().splitlines()[-1])
                actual = {"initial_output": actual_full.get("initial_output"), "outputs": actual_full.get("outputs", [])}
                ok = actual == expected
                err = None
            except Exception as e:  # noqa: BLE001
                actual = None
                ok = False
                err = str(e)
            if ok:
                passed += 1
            else:
                failed += 1
            results.append({"id": cid, "passed": ok, "expected": expected, "actual": actual, "error": err})
    return {"passed": passed, "failed": failed, "total": len(tests), "results": results}


def _c_run_session(proc: subprocess.Popen[str], machine: dict[str, Any], inputs: list[str], timeout: int) -> dict[str, Any]:
    """Run one test case against a running compiled C harness process."""
    def send(obj: dict[str, Any]) -> dict[str, Any]:
        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("C harness exited unexpectedly")
        return json.loads(line)

    # reset
    r = send({"cmd": "reset"})
    if not r.get("ok"):
        raise RuntimeError(r.get("error", "reset failed"))
    initial_output = r.get("output")  # None for Mealy, value for Moore

    outputs = []
    for sym in inputs:
        # send symbolic input name (harness accepts string)
        r = send({"cmd": "step", "input": sym})
        if not r.get("ok"):
            raise RuntimeError(r.get("error", "step failed"))
        outputs.append(r.get("output"))
    return {"initial_output": initial_output, "outputs": outputs}


def run_generated_c(machine: dict[str, Any], code: str, tests: list[dict[str, Any]], timeout: int = DEFAULT_TIMEOUT) -> dict[str, Any]:
    """Compile and execute generated C code against tests.

    Returns per-test results; compile failures are reported as a suite-level error
    on each test.
    """
    report = validate_machine(machine)
    if not report["valid"]:
        raise FSMError(f"Invalid machine: {report['errors'][0]}", report["errors"])

    compiler = _find_c_compiler()
    if compiler is None:
        err = "No C compiler found (need gcc or clang in PATH)."
        results = [
            {"id": c.get("id"), "passed": False, "expected": _normalize_expected(c.get("expected", {})), "actual": None, "error": err}
            for c in tests
        ]
        return {"passed": 0, "failed": len(tests), "total": len(tests), "results": results, "compiler": None}

    results = []
    passed = failed = 0
    with tempfile.TemporaryDirectory(prefix="fsm_c_") as td:
        src = Path(td) / "fsm.c"
        exe = Path(td) / ("fsm.exe" if os.name == "nt" else "fsm")
        src.write_text(code, encoding="utf-8")
        comp = subprocess.run([compiler, "-O2", "-std=c11", "-Wall", "-Wextra", "-o", str(exe), str(src)], text=True, capture_output=True, timeout=timeout)
        if comp.returncode != 0:
            err = "Compilation failed:\n" + (comp.stderr or comp.stdout or "").strip()
            for case in tests:
                failed += 1
                results.append({"id": case.get("id"), "passed": False, "expected": _normalize_expected(case.get("expected", {})), "actual": None, "error": err})
            return {"passed": 0, "failed": failed, "total": len(tests), "results": results, "compiler": compiler}

        for case in tests:
            cid = case.get("id")
            inputs = case.get("inputs", [])
            expected = _normalize_expected(case.get("expected", {}))
            proc = None
            try:
                proc = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                actual = _c_run_session(proc, machine, inputs, timeout)
                ok = actual == expected
                err = None
            except Exception as e:  # noqa: BLE001
                actual = None
                ok = False
                # include stderr if available
                stderr = ""
                try:
                    if proc and proc.stderr:
                        stderr = proc.stderr.read() or ""
                except Exception:
                    stderr = ""
                err = str(e) + (("\n" + stderr.strip()) if stderr.strip() else "")
            finally:
                if proc is not None:
                    try:
                        if proc.stdin:
                            proc.stdin.write('{"cmd":"quit"}\n')
                            proc.stdin.flush()
                    except Exception:
                        pass
                    try:
                        proc.kill()
                    except Exception:
                        pass
            if ok:
                passed += 1
            else:
                failed += 1
            results.append({"id": cid, "passed": ok, "expected": expected, "actual": actual, "error": err})
    return {"passed": passed, "failed": failed, "total": len(tests), "results": results, "compiler": compiler}


def _compiled_c_executable(code: str, timeout: int) -> Path:
    """Compile generated C once per source hash and return the executable path."""
    key = hashlib.sha256(code.encode("utf-8")).hexdigest()
    cached = _COMPILED.get(key)
    if cached is not None and cached.exists():
        return cached
    compiler = _find_c_compiler()
    if compiler is None:
        raise RuntimeError("No C compiler found (need gcc or clang in PATH).")
    src = _CACHE_DIR / f"{key}.c"
    exe = _CACHE_DIR / f"{key}{'.exe' if os.name == 'nt' else ''}"
    src.write_text(code, encoding="utf-8")
    comp = subprocess.run(
        [compiler, "-O2", "-std=c11", "-Wall", "-Wextra", "-o", str(exe), str(src)],
        text=True,
        capture_output=True,
        timeout=timeout,
    )
    if comp.returncode != 0:
        raise RuntimeError("Compilation failed:\n" + (comp.stderr or comp.stdout or "").strip())
    _COMPILED[key] = exe
    return exe


def _run_python_inputs(code: str, inputs: list[str], timeout: int) -> dict[str, Any]:
    """Execute generated Python for one input sequence, returning initial/outputs."""
    key = hashlib.sha256(code.encode("utf-8")).hexdigest()
    mod = _CACHE_DIR / f"{key}.py"
    if not mod.exists():
        mod.write_text(code, encoding="utf-8")
    proc = subprocess.run(
        ["python3", str(mod)],
        input=json.dumps({"inputs": inputs}),
        text=True,
        capture_output=True,
        timeout=timeout,
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or "python runtime error").strip())
    data = json.loads(proc.stdout.strip().splitlines()[-1])
    return {"initial_output": data.get("initial_output"), "outputs": list(data.get("outputs", []))}


def run_single_test(
    machine: dict[str, Any],
    inputs: list[str],
    target: str = "reference",
    timeout: int = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Execute one input sequence against a target with fresh reset semantics.

    This is the adapter expected by ``app.conformance.run_test_suite`` for
    ``python``, ``c_switch`` and ``c_table`` targets. Always returns
    ``{"initial_output": str | None, "outputs": list[str]}`` or raises.
    """
    if target not in SUPPORTED_TARGETS:
        raise FSMError(f"Unsupported execution target {target!r}. Expected one of: {', '.join(SUPPORTED_TARGETS)}.")
    report = validate_machine(machine)
    if not report["valid"]:
        raise FSMError(f"Invalid machine: {report['errors'][0]}", report["errors"])

    if target == "reference":
        sim = simulate_machine(machine, inputs)
        return {"initial_output": sim["initial_output"], "outputs": list(sim["outputs"])}
    if target == "python":
        return _run_python_inputs(generate_python(machine)["code"], inputs, timeout)
    style = "switch" if target == "c_switch" else "table"
    exe = _compiled_c_executable(generate_c(machine, style=style)["code"], timeout)
    proc = None
    try:
        proc = subprocess.Popen(
            [str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        return _c_run_session(proc, machine, inputs, timeout)
    finally:
        if proc is not None:
            try:
                if proc.stdin:
                    proc.stdin.write('{"cmd":"quit"}\n')
                    proc.stdin.flush()
            except Exception:
                pass
            try:
                proc.kill()
            except Exception:
                pass
