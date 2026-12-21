"""Empirical evaluation helpers for W-method, Wp-method, random testing, and 50 mutants.

Run directly from ``backend/`` to reproduce the full project evaluation tables:

    python -m app.conformance.evaluation ../examples
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

from .errors import ConformanceError
from .generators import generate_tests
from .mutants import build_fifty_mutant_benchmark
from .runner import run_test_suite

CONTROLLER_EXAMPLES = (
    "mealy/coffee_machine.json",
    "mealy/sequence_detector_101.json",
    "mealy/turnstile.json",
    "moore/door_controller.json",
    "moore/keypad_lock.json",
    "moore/traffic_light.json",
)


def evaluate_mutants(
    reference_machine: dict[str, Any],
    mutants: list[dict[str, Any]],
    methods: list[tuple[str, str, dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    """Compare test generation methods against ``reference_machine`` and ``mutants``.

    Parameters
    ----------
    reference_machine:
        Valid, deterministic, complete, minimized reference FSM.
    mutants:
        List of mutant records (each with ``id``, ``category``, ``extra_states``,
        ``description``, ``machine``).
    methods:
        List of ``(label, method_name, options)`` tuples. Defaults to:
        - ``("W (k=0)", "w", {"extra_states": 0})``
        - ``("Wp (k=0)", "wp", {"extra_states": 0})``
        - ``("W (k=1)", "w", {"extra_states": 1})``
        - ``("Wp (k=1)", "wp", {"extra_states": 1})``
        - ``("Random (seed=42)", "random", {"num_tests": 20, "max_length": 10, "seed": 42})``
    """
    if methods is None:
        methods = [
            ("W (k=0)", "w", {"extra_states": 0}),
            ("Wp (k=0)", "wp", {"extra_states": 0}),
            ("W (k=1)", "w", {"extra_states": 1}),
            ("Wp (k=1)", "wp", {"extra_states": 1}),
            ("Random (seed=42)", "random", {"num_tests": 20, "max_length": 10, "seed": 42}),
        ]

    method_summaries: dict[str, dict[str, Any]] = {}
    per_mutant: dict[str, dict[str, Any]] = {
        mut["id"]: {
            "id": mut["id"],
            "source_machine": mut.get("source_machine", reference_machine.get("name", "")),
            "machine_type": mut.get("machine_type", reference_machine["type"]),
            "category": mut["category"],
            "extra_states": mut["extra_states"],
            "description": mut["description"],
            "detected_by": {},
        }
        for mut in mutants
    }

    for label, method_name, opts in methods:
        suite = generate_tests(reference_machine, method_name, opts)
        tests = suite["tests"]

        # Sanity check: reference machine must pass 100% of its own suite.
        ref_run = run_test_suite(reference_machine, tests, target="reference")
        if ref_run["failed"] != 0:
            raise ConformanceError(
                f"Reference machine failed {ref_run['failed']} test(s) under {label}."
            )

        detected = 0
        survived = 0
        for mut in mutants:
            run = run_test_suite(mut["machine"], tests, target="reference")
            is_detected = run["failed"] > 0
            per_mutant[mut["id"]]["detected_by"][label] = is_detected
            if is_detected:
                detected += 1
            else:
                survived += 1

        total = len(mutants)
        method_summaries[label] = {
            "method": method_name,
            "options": suite["options"],
            "total_tests": suite["total_tests"],
            "total_input_length": suite["metadata"]["total_input_length"],
            "mutants_total": total,
            "mutants_detected": detected,
            "mutants_survived": survived,
            "detection_rate": round((detected / total) * 100.0, 2) if total else 0.0,
        }

    return {
        "machine_name": reference_machine.get("name", ""),
        "machine_type": reference_machine["type"],
        "state_count": len(reference_machine["states"]),
        "input_count": len(reference_machine["inputs"]),
        "methods": method_summaries,
        "mutants": list(per_mutant.values()),
    }


def run_extra_state_experiment(
    machine: dict[str, Any],
    bounds: tuple[int, ...] = (0, 1, 2),
) -> list[dict[str, Any]]:
    """Measure W and Wp suite sizes and total input lengths across extra-state bounds."""
    rows: list[dict[str, Any]] = []
    for k in bounds:
        w_suite = generate_tests(machine, "w", {"extra_states": k})
        wp_suite = generate_tests(machine, "wp", {"extra_states": k})
        rows.append(
            {
                "machine_name": machine.get("name", ""),
                "machine_type": machine["type"],
                "state_count": len(machine["states"]),
                "extra_states": k,
                "w_tests": w_suite["total_tests"],
                "w_total_inputs": w_suite["metadata"]["total_input_length"],
                "wp_tests": wp_suite["total_tests"],
                "wp_total_inputs": wp_suite["metadata"]["total_input_length"],
            }
        )
    return rows


def run_full_evaluation(
    examples_dir: str | Path,
    seed: int = 42,
    random_num_tests: int = 20,
    random_max_length: int = 10,
) -> dict[str, Any]:
    """Run the 6-controller, 50-mutant, and extra-state-bound evaluation suite."""
    root = Path(examples_dir)
    machines: list[dict[str, Any]] = []
    for rel_path in CONTROLLER_EXAMPLES:
        full_path = root / rel_path
        if not full_path.is_file():
            raise ConformanceError(f"Expected controller example not found: {full_path}")
        machines.append(json.loads(full_path.read_text(encoding="utf-8")))

    benchmark_mutants = build_fifty_mutant_benchmark(machines, total_mutants=50)
    by_machine: dict[str, list[dict[str, Any]]] = {}
    for mut in benchmark_mutants:
        by_machine.setdefault(mut["source_machine"], []).append(mut)

    method_specs = [
        ("W (k=0)", "w", {"extra_states": 0}),
        ("Wp (k=0)", "wp", {"extra_states": 0}),
        ("W (k=1)", "w", {"extra_states": 1}),
        ("Wp (k=1)", "wp", {"extra_states": 1}),
        (
            f"Random (n={random_num_tests}, L={random_max_length}, seed={seed})",
            "random",
            {"num_tests": random_num_tests, "max_length": random_max_length, "seed": seed},
        ),
    ]

    controller_results: list[dict[str, Any]] = []
    all_mutant_rows: list[dict[str, Any]] = []
    extra_state_rows: list[dict[str, Any]] = []

    aggregate: dict[str, dict[str, Any]] = {
        label: {
            "total_tests": 0,
            "total_input_length": 0,
            "mutants_detected": 0,
            "mutants_survived": 0,
        }
        for label, _, _ in method_specs
    }

    for machine in machines:
        name = machine["name"]
        m_mutants = by_machine.get(name, [])
        res = evaluate_mutants(machine, m_mutants, methods=method_specs)
        controller_results.append(res)
        all_mutant_rows.extend(res["mutants"])
        extra_state_rows.extend(run_extra_state_experiment(machine, bounds=(0, 1, 2)))

        for label, _, _ in method_specs:
            stats = res["methods"][label]
            aggregate[label]["total_tests"] += stats["total_tests"]
            aggregate[label]["total_input_length"] += stats["total_input_length"]
            aggregate[label]["mutants_detected"] += stats["mutants_detected"]
            aggregate[label]["mutants_survived"] += stats["mutants_survived"]

    for label, stats in aggregate.items():
        total = stats["mutants_detected"] + stats["mutants_survived"]
        stats["mutants_total"] = total
        stats["detection_rate"] = round((stats["mutants_detected"] / total) * 100.0, 2) if total else 0.0

    all_mutant_rows.sort(key=lambda r: r["id"])
    return {
        "total_mutants": len(all_mutant_rows),
        "seed": seed,
        "aggregate": aggregate,
        "controllers": controller_results,
        "extra_state_experiments": extra_state_rows,
        "mutants": all_mutant_rows,
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    examples_dir = Path(args[0]) if args else Path("../examples")
    report = run_full_evaluation(examples_dir)

    print("=== Aggregate Comparison Across 6 Controllers (50 Distinct Mutants) ===")
    for label, stats in report["aggregate"].items():
        print(
            f"  {label:32s} | tests={stats['total_tests']:4d} | "
            f"inputs={stats['total_input_length']:5d} | "
            f"detected={stats['mutants_detected']:2d}/{stats['mutants_total']} "
            f"({stats['detection_rate']:6.2f}%) | survived={stats['mutants_survived']:2d}"
        )

    print("\n=== Extra-State Bound Sensitivity (W vs Wp) ===")
    for row in report["extra_state_experiments"]:
        print(
            f"  {row['machine_name']:28s} (n={row['state_count']}, k={row['extra_states']}) | "
            f"W: {row['w_tests']:3d} tests ({row['w_total_inputs']:4d} inputs) | "
            f"Wp: {row['wp_tests']:3d} tests ({row['wp_total_inputs']:4d} inputs)"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
