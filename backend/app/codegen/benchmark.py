"""Benchmark switch-based vs table-based generated C across the 6 controller examples.

Usage (from ``backend/``):
    PYTHONPATH=. python -m app.codegen.benchmark ../examples
    PYTHONPATH=. python -m app.codegen.benchmark ../examples --markdown
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from app.codegen import generate_c
from app.conformance import generate_tests
from app.runtime.runner import _c_run_session, _find_c_compiler, run_generated_c

CONTROLLERS = [
    ("Turnstile", "mealy/turnstile.json"),
    ("Sequence Detector 101", "mealy/sequence_detector_101.json"),
    ("Coffee Machine", "mealy/coffee_machine.json"),
    ("Traffic Light", "moore/traffic_light.json"),
    ("Automatic Door Controller", "moore/door_controller.json"),
    ("Keypad Lock", "moore/keypad_lock.json"),
]


def _get_environment(compiler: str) -> dict[str, str]:
    cc_ver = subprocess.run([compiler, "--version"], text=True, capture_output=True, check=False)
    compiler_line = (cc_ver.stdout or cc_ver.stderr or compiler).splitlines()[0].strip()
    cpu = platform.processor() or "unknown"
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    return {
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "cpu": cpu,
        "compiler": compiler_line,
        "flags": "-O2 -std=c11 -Wall -Wextra",
        "python": platform.python_version(),
    }


def _benchmark_style(
    machine: dict[str, Any],
    tests: list[dict[str, Any]],
    style: str,
    compiler: str,
    repeats: int,
) -> dict[str, Any]:
    gen = generate_c(machine, style=style)
    code = gen["code"]
    source_bytes = len(code.encode("utf-8"))
    source_lines = len(code.splitlines())

    # Functional verification via the standard desktop runtime (fresh reset per test).
    verify = run_generated_c(machine, code, tests)
    if verify["failed"] != 0:
        raise RuntimeError(
            f"{machine.get('name')} ({style}) failed {verify['failed']} conformance tests: {verify['results']}"
        )

    # Compile once and measure repeated test-suite execution in a persistent process
    # (every test still resets fsm_state via {"cmd": "reset"}).
    with tempfile.TemporaryDirectory(prefix=f"bench_{style}_") as td:
        src = Path(td) / f"fsm_{style}.c"
        exe = Path(td) / f"fsm_{style}"
        src.write_text(code, encoding="utf-8")
        subprocess.run(
            [compiler, "-O2", "-std=c11", "-Wall", "-Wextra", "-o", str(exe), str(src)],
            check=True,
            capture_output=True,
            text=True,
        )
        binary_bytes = exe.stat().st_size

        proc = subprocess.Popen(
            [str(exe)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            start = time.perf_counter()
            for _ in range(repeats):
                for case in tests:
                    actual = _c_run_session(proc, machine, case["inputs"], timeout=10)
                    if actual != case["expected"]:
                        raise RuntimeError(f"Output mismatch on {case['id']} ({style})")
            elapsed_ms = (time.perf_counter() - start) * 1000.0
        finally:
            try:
                if proc.stdin:
                    proc.stdin.write('{"cmd":"quit"}\n')
                    proc.stdin.flush()
            except Exception:
                pass
            proc.kill()
            proc.wait(timeout=5)

    return {
        "source_bytes": source_bytes,
        "source_lines": source_lines,
        "binary_bytes": binary_bytes,
        "elapsed_ms_total": elapsed_ms,
        "elapsed_ms_per_suite": elapsed_ms / repeats,
        "tests_passed": verify["passed"],
        "tests_total": verify["total"],
    }


def run_benchmark(examples_dir: Path, repeats: int = 50) -> dict[str, Any]:
    compiler = _find_c_compiler()
    if compiler is None:
        raise RuntimeError("No C compiler (gcc/clang/cc) found in PATH.")

    rows = []
    for label, rel_path in CONTROLLERS:
        machine = json.loads((examples_dir / rel_path).read_text(encoding="utf-8"))
        suite = generate_tests(machine, method="w", options={"extra_states": 1})
        tests = suite["tests"]
        total_inputs = sum(len(t["inputs"]) for t in tests)

        sw = _benchmark_style(machine, tests, "switch", compiler, repeats)
        tb = _benchmark_style(machine, tests, "table", compiler, repeats)
        rows.append(
            {
                "controller": label,
                "suite_tests": len(tests),
                "suite_inputs": total_inputs,
                "switch": sw,
                "table": tb,
            }
        )

    return {
        "environment": _get_environment(compiler),
        "repeats": repeats,
        "rows": rows,
    }


def format_markdown(report: dict[str, Any]) -> str:
    env = report["environment"]
    repeats = report["repeats"]
    lines = [
        f"Environment: `{env['os']}`, CPU `{env['cpu']}`, compiler `{env['compiler']}` (`{env['flags']}`), Python `{env['python']}`.",
        f"Each controller was tested with its `W (k=1)` suite (per-test reset, identical inputs for both styles, `100%` pass rate) over {repeats} suite runs.",
        "",
        "| Controller | Tests (inputs) | Switch: code size | Table: code size | Switch: run time (per suite) | Table: run time (per suite) | Match |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for r in report["rows"]:
        sw = r["switch"]
        tb = r["table"]
        lines.append(
            f"| {r['controller']} | {r['suite_tests']} ({r['suite_inputs']}) | "
            f"{sw['source_bytes']} B ({sw['source_lines']} lines) | "
            f"{tb['source_bytes']} B ({tb['source_lines']} lines) | "
            f"{sw['elapsed_ms_per_suite']:.2f} ms | "
            f"{tb['elapsed_ms_per_suite']:.2f} ms | "
            f"Yes ({sw['tests_passed']}/{sw['tests_total']}) |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark C switch vs table code generation.")
    parser.add_argument("examples_dir", nargs="?", default="../examples")
    parser.add_argument("--repeats", type=int, default=50)
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args(argv)

    report = run_benchmark(Path(args.examples_dir), repeats=args.repeats)
    if args.markdown:
        print(format_markdown(report))
    else:
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
