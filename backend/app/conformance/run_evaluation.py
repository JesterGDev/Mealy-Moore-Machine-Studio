"""CLI runner for the conformance and 50-mutant evaluation suite.

Usage (from ``backend/``):
    python -m app.conformance.run_evaluation ../examples
    python -m app.conformance.run_evaluation ../examples --markdown
    python -m app.conformance.run_evaluation ../examples --json report.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .evaluation import run_full_evaluation


def _format_markdown(report: dict) -> str:
    lines: list[str] = []
    lines.append("## Aggregate Comparison Across 6 Controllers (50 Distinct Mutants)\n")
    lines.append("| Method | Total Tests | Total Input Length | Detected | Survived | Detection Rate |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    for label, stats in report["aggregate"].items():
        lines.append(
            f"| {label} | {stats['total_tests']} | {stats['total_input_length']} | "
            f"{stats['mutants_detected']}/{stats['mutants_total']} | "
            f"{stats['mutants_survived']} | {stats['detection_rate']:.2f}% |"
        )

    lines.append("\n## Extra-State Bound Sensitivity (W vs Wp)\n")
    lines.append("| Controller | Type | States (n) | Bound (k) | W Tests | W Inputs | Wp Tests | Wp Inputs |")
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for row in report["extra_state_experiments"]:
        lines.append(
            f"| {row['machine_name']} | {row['machine_type']} | {row['state_count']} | "
            f"{row['extra_states']} | {row['w_tests']} | {row['w_total_inputs']} | "
            f"{row['wp_tests']} | {row['wp_total_inputs']} |"
        )

    lines.append("\n## 50-Mutant Detection Breakdown\n")
    method_labels = list(report["aggregate"].keys())
    header = "| ID | Controller | Category | Extra States | " + " | ".join(method_labels) + " |"
    sep = "| --- | --- | --- | ---: | " + " | ".join(["---"] * len(method_labels)) + " |"
    lines.append(header)
    lines.append(sep)
    for mut in report["mutants"]:
        flags = " | ".join(
            "Yes" if mut["detected_by"].get(lbl) else "No" for lbl in method_labels
        )
        lines.append(
            f"| {mut['id']} | {mut['source_machine']} | {mut['category']} | "
            f"{mut['extra_states']} | {flags} |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run W, Wp, random, and 50-mutant conformance evaluation."
    )
    parser.add_argument(
        "examples_dir",
        nargs="?",
        default="../examples",
        help="Path to the examples directory (default: ../examples).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for the random testing baseline (default: 42).",
    )
    parser.add_argument(
        "--markdown",
        action="store_true",
        help="Print results as Markdown tables.",
    )
    parser.add_argument(
        "--json",
        dest="json_out",
        default=None,
        help="Optional output path to save the full JSON evaluation report.",
    )
    args = parser.parse_args(argv)

    report = run_full_evaluation(Path(args.examples_dir), seed=args.seed)

    if args.json_out:
        out_path = Path(args.json_out)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Saved JSON report to {out_path}")

    if args.markdown:
        print(_format_markdown(report))
    else:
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
                f"  {row['machine_name']:35s} (n={row['state_count']}, k={row['extra_states']}) | "
                f"W: {row['w_tests']:3d} tests ({row['w_total_inputs']:4d} inputs) | "
                f"Wp: {row['wp_tests']:3d} tests ({row['wp_total_inputs']:4d} inputs)"
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
