"""Conformance and mutation testing module (Owner: Talha Khan).

Public API matching ``docs/api-contract.md``:
- ``generate_tests(machine, method, options=None)``
- ``run_test_suite(machine, tests, target="reference", runner=None)``

Mutation testing and evaluation utilities:
- ``generate_mutants``, ``build_fifty_mutant_benchmark``, ``are_machines_equivalent``
- ``evaluate_mutants``, ``run_extra_state_experiment``, ``run_full_evaluation``
- ``ConformanceError``
"""

from .errors import ConformanceError
from .evaluation import (
    evaluate_mutants,
    run_extra_state_experiment,
    run_full_evaluation,
)
from .generators import (
    RANDOM_ASSUMPTIONS,
    SUPPORTED_METHODS,
    W_METHOD_ASSUMPTIONS,
    WP_METHOD_ASSUMPTIONS,
    generate_tests,
)
from .mutants import (
    FAULT_CATEGORIES,
    are_machines_equivalent,
    build_fifty_mutant_benchmark,
    generate_mutants,
)
from .runner import SUPPORTED_TARGETS, run_test_suite

__all__ = [
    "ConformanceError",
    "FAULT_CATEGORIES",
    "RANDOM_ASSUMPTIONS",
    "SUPPORTED_METHODS",
    "SUPPORTED_TARGETS",
    "WP_METHOD_ASSUMPTIONS",
    "W_METHOD_ASSUMPTIONS",
    "are_machines_equivalent",
    "build_fifty_mutant_benchmark",
    "evaluate_mutants",
    "generate_mutants",
    "generate_tests",
    "run_extra_state_experiment",
    "run_full_evaluation",
    "run_test_suite",
]
