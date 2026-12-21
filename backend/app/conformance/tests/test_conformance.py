"""Comprehensive unit tests for ``app.conformance`` (Owner: Talha Khan).

Run from ``backend/`` with:
    python -m unittest discover -s app/conformance/tests -v
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

from app.conformance import (
    ConformanceError,
    FAULT_CATEGORIES,
    are_machines_equivalent,
    build_fifty_mutant_benchmark,
    evaluate_mutants,
    generate_mutants,
    generate_tests,
    run_extra_state_experiment,
    run_full_evaluation,
    run_test_suite,
)
from app.fsm_core import simulate_machine, validate_machine

REPO_ROOT = Path(__file__).resolve().parents[4]
EXAMPLES_DIR = REPO_ROOT / "examples"


def _load_example(rel_path: str) -> dict:
    return json.loads((EXAMPLES_DIR / rel_path).read_text(encoding="utf-8"))


class TestPreconditionsAndValidation(unittest.TestCase):
    def setUp(self) -> None:
        self.mealy = _load_example("mealy/simple_vending_machine.json")
        self.moore = _load_example("moore/simple_moore_example.json")

    def test_invalid_method_raises(self) -> None:
        with self.assertRaises(ConformanceError):
            generate_tests(self.mealy, "invalid_method")

    def test_negative_extra_states_raises(self) -> None:
        with self.assertRaises(ConformanceError):
            generate_tests(self.mealy, "w", {"extra_states": -1})
        with self.assertRaises(ConformanceError):
            generate_tests(self.mealy, "wp", {"extra_states": True})

    def test_incomplete_machine_rejected_for_all_methods(self) -> None:
        incomplete = copy.deepcopy(self.mealy)
        incomplete["transitions"].pop()
        for method in ("w", "wp", "random"):
            with self.assertRaises(ConformanceError) as ctx:
                generate_tests(incomplete, method)
            self.assertIn("complete", ctx.exception.message.lower())

    def test_nondeterministic_machine_rejected(self) -> None:
        nondet = copy.deepcopy(self.mealy)
        nondet["transitions"].append(
            {"from": "S0", "input": "coin", "to": "S0", "output": "wait"}
        )
        for method in ("w", "wp", "random"):
            with self.assertRaises(ConformanceError):
                generate_tests(nondet, method)

    def test_non_minimal_equivalent_states_rejected_for_w_and_wp(self) -> None:
        non_min = copy.deepcopy(self.mealy)
        non_min["states"].append({"id": "S2", "name": "Duplicate Empty"})
        non_min["transitions"].extend(
            [
                {"from": "S2", "input": "coin", "to": "S1", "output": "ready"},
                {"from": "S2", "input": "select", "to": "S2", "output": "wait"},
            ]
        )
        # Make S2 reachable by redirecting (S0, select) -> S2.
        for tr in non_min["transitions"]:
            if tr["from"] == "S0" and tr["input"] == "select":
                tr["to"] = "S2"

        for method in ("w", "wp"):
            with self.assertRaises(ConformanceError) as ctx:
                generate_tests(non_min, method)
            self.assertIn("minimize", ctx.exception.message.lower())

        # Random testing is still allowed on a valid, deterministic, complete machine.
        rand_suite = generate_tests(non_min, "random", {"num_tests": 5, "seed": 7})
        self.assertEqual(rand_suite["total_tests"], 5)

    def test_unreachable_state_rejected_for_w_and_wp(self) -> None:
        with_unreachable = copy.deepcopy(self.mealy)
        with_unreachable["states"].append({"id": "S9", "name": "Unreachable"})
        with_unreachable["transitions"].extend(
            [
                {"from": "S9", "input": "coin", "to": "S9", "output": "dispense"},
                {"from": "S9", "input": "select", "to": "S9", "output": "dispense"},
            ]
        )
        for method in ("w", "wp"):
            with self.assertRaises(ConformanceError) as ctx:
                generate_tests(with_unreachable, method)
            self.assertIn("unreachable", ctx.exception.message.lower())


class TestWAndWpGeneration(unittest.TestCase):
    def setUp(self) -> None:
        self.mealy = _load_example("mealy/simple_vending_machine.json")
        self.moore = _load_example("moore/simple_moore_example.json")
        self.coffee = _load_example("mealy/coffee_machine.json")
        self.door = _load_example("moore/door_controller.json")

    def _assert_suite_valid(self, machine: dict, suite: dict) -> None:
        self.assertEqual(suite["total_tests"], len(suite["tests"]))
        self.assertGreater(suite["total_tests"], 0)
        self.assertIsInstance(suite["warnings"], list)

        # Prefix-free check for W/Wp suites.
        seqs = [tuple(t["inputs"]) for t in suite["tests"]]
        self.assertEqual(len(seqs), len(set(seqs)))
        for i, a in enumerate(seqs):
            for j, b in enumerate(seqs):
                if i != j and len(a) < len(b):
                    self.assertNotEqual(b[: len(a)], a)

        # Expected outputs match fsm_core.simulate_machine exactly.
        for t in suite["tests"]:
            sim = simulate_machine(machine, t["inputs"])
            self.assertEqual(t["expected"]["initial_output"], sim["initial_output"])
            self.assertEqual(t["expected"]["outputs"], sim["outputs"])
            if machine["type"] == "mealy":
                self.assertIsNone(t["expected"]["initial_output"])
            else:
                self.assertIsNotNone(t["expected"]["initial_output"])

        # Reference machine passes 100%.
        run = run_test_suite(machine, suite["tests"], target="reference")
        self.assertEqual(run["passed"], suite["total_tests"])
        self.assertEqual(run["failed"], 0)

    def test_mealy_and_moore_w_and_wp_suites(self) -> None:
        for machine in (self.mealy, self.moore, self.coffee, self.door):
            for k in (0, 1):
                w_suite = generate_tests(machine, "w", {"extra_states": k})
                wp_suite = generate_tests(machine, "wp", {"extra_states": k})
                self._assert_suite_valid(machine, w_suite)
                self._assert_suite_valid(machine, wp_suite)
                # Wp suite size must never exceed W suite size.
                self.assertLessEqual(wp_suite["total_tests"], w_suite["total_tests"])
                self.assertLessEqual(
                    wp_suite["metadata"]["total_input_length"],
                    w_suite["metadata"]["total_input_length"],
                )

    def test_reproducibility(self) -> None:
        w1 = generate_tests(self.coffee, "w", {"extra_states": 1})
        w2 = generate_tests(self.coffee, "w", {"extra_states": 1})
        self.assertEqual(w1["tests"], w2["tests"])

        wp1 = generate_tests(self.door, "wp", {"extra_states": 1})
        wp2 = generate_tests(self.door, "wp", {"extra_states": 1})
        self.assertEqual(wp1["tests"], wp2["tests"])

    def test_w_and_wp_detect_all_zero_and_one_extra_state_mutants(self) -> None:
        """Formal completeness verification: W and Wp must catch 100% of mutants within bound k."""
        for machine in (self.mealy, self.moore, self.coffee, self.door):
            mutants = generate_mutants(machine)
            zero_extra = [m for m in mutants if m["extra_states"] == 0]
            one_extra = [m for m in mutants if m["extra_states"] == 1]

            w0 = generate_tests(machine, "w", {"extra_states": 0})["tests"]
            wp0 = generate_tests(machine, "wp", {"extra_states": 0})["tests"]
            for mut in zero_extra:
                self.assertGreater(
                    run_test_suite(mut["machine"], w0)["failed"],
                    0,
                    f"W(k=0) missed 0-extra-state mutant: {mut['description']}",
                )
                self.assertGreater(
                    run_test_suite(mut["machine"], wp0)["failed"],
                    0,
                    f"Wp(k=0) missed 0-extra-state mutant: {mut['description']}",
                )

            w1 = generate_tests(machine, "w", {"extra_states": 1})["tests"]
            wp1 = generate_tests(machine, "wp", {"extra_states": 1})["tests"]
            for mut in one_extra:
                self.assertGreater(
                    run_test_suite(mut["machine"], w1)["failed"],
                    0,
                    f"W(k=1) missed 1-extra-state mutant: {mut['description']}",
                )
                self.assertGreater(
                    run_test_suite(mut["machine"], wp1)["failed"],
                    0,
                    f"Wp(k=1) missed 1-extra-state mutant: {mut['description']}",
                )


class TestRandomGeneratorAndRunner(unittest.TestCase):
    def setUp(self) -> None:
        self.mealy = _load_example("mealy/simple_vending_machine.json")
        self.moore = _load_example("moore/simple_moore_example.json")

    def test_random_seed_reproducibility(self) -> None:
        r1 = generate_tests(self.mealy, "random", {"num_tests": 15, "max_length": 8, "seed": 123})
        r2 = generate_tests(self.mealy, "random", {"num_tests": 15, "max_length": 8, "seed": 123})
        r3 = generate_tests(self.mealy, "random", {"num_tests": 15, "max_length": 8, "seed": 999})
        self.assertEqual(r1["tests"], r2["tests"])
        self.assertNotEqual(r1["tests"], r3["tests"])
        self.assertEqual(r1["metadata"]["seed"], 123)
        self.assertEqual(r1["total_tests"], 15)

    def test_random_invalid_options(self) -> None:
        with self.assertRaises(ConformanceError):
            generate_tests(self.mealy, "random", {"min_length": 10, "max_length": 5})
        with self.assertRaises(ConformanceError):
            generate_tests(self.mealy, "random", {"num_tests": 0})
        with self.assertRaises(ConformanceError):
            generate_tests(self.mealy, "random", {"seed": "abc"})

    def test_runner_per_test_reset_and_custom_runner(self) -> None:
        suite = generate_tests(self.moore, "w", {"extra_states": 0})
        calls: list[list[str]] = []

        def custom_runner(machine: dict, inputs: list[str]) -> dict:
            calls.append(list(inputs))
            sim = simulate_machine(machine, inputs)
            return {"initial_output": sim["initial_output"], "outputs": sim["outputs"]}

        result = run_test_suite(self.moore, suite["tests"], target="c_switch", runner=custom_runner)
        self.assertEqual(result["passed"], suite["total_tests"])
        self.assertEqual(result["failed"], 0)
        self.assertEqual(len(calls), suite["total_tests"])

    def test_runner_reports_runtime_errors_cleanly(self) -> None:
        suite = generate_tests(self.mealy, "w", {"extra_states": 0})

        def failing_runner(_machine: dict, _inputs: list[str]) -> dict:
            raise RuntimeError("gcc exited with code 1")

        result = run_test_suite(self.mealy, suite["tests"], target="c_table", runner=failing_runner)
        self.assertEqual(result["passed"], 0)
        self.assertEqual(result["failed"], suite["total_tests"])
        self.assertIn("gcc", result["results"][0]["error"])

    def test_runner_rejects_unknown_target(self) -> None:
        suite = generate_tests(self.mealy, "w", {"extra_states": 0})
        with self.assertRaises(ConformanceError):
            run_test_suite(self.mealy, suite["tests"], target="unknown_target")


class TestMutantsAndEvaluation(unittest.TestCase):
    def test_fifty_distinct_executable_mutants_across_six_controllers(self) -> None:
        report = run_full_evaluation(EXAMPLES_DIR, seed=42)
        self.assertEqual(report["total_mutants"], 50)
        self.assertEqual(len(report["mutants"]), 50)

        ids = [m["id"] for m in report["mutants"]]
        self.assertEqual(len(set(ids)), 50)
        self.assertEqual(ids[0], "M001")
        self.assertEqual(ids[-1], "M050")

        # All four fault categories are represented.
        categories_present = {m["category"] for m in report["mutants"]}
        for cat in FAULT_CATEGORIES:
            self.assertIn(cat, categories_present)

        # W(k=1) and Wp(k=1) must detect 50/50 mutants (all mutants have <= 1 extra state).
        self.assertEqual(report["aggregate"]["W (k=1)"]["mutants_detected"], 50)
        self.assertEqual(report["aggregate"]["Wp (k=1)"]["mutants_detected"], 50)
        self.assertEqual(report["aggregate"]["W (k=1)"]["mutants_survived"], 0)
        self.assertEqual(report["aggregate"]["Wp (k=1)"]["mutants_survived"], 0)

    def test_generated_mutants_are_valid_and_non_equivalent(self) -> None:
        coffee = _load_example("mealy/coffee_machine.json")
        mutants = generate_mutants(coffee, max_mutants=12)
        self.assertEqual(len(mutants), 12)
        for mut in mutants:
            v = validate_machine(mut["machine"])
            self.assertTrue(v["valid"])
            self.assertTrue(v["deterministic"])
            self.assertTrue(v["complete"])
            self.assertFalse(are_machines_equivalent(coffee, mut["machine"]))

    def test_extra_state_experiment(self) -> None:
        turnstile = _load_example("mealy/turnstile.json")
        rows = run_extra_state_experiment(turnstile, bounds=(0, 1, 2))
        self.assertEqual(len(rows), 3)
        # Suite size grows monotonically with extra_states.
        self.assertLessEqual(rows[0]["w_tests"], rows[1]["w_tests"])
        self.assertLessEqual(rows[1]["w_tests"], rows[2]["w_tests"])


if __name__ == "__main__":
    unittest.main()
