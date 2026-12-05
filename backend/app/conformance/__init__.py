"""Conformance and mutation testing package (owned by Talha Khan).

Provides W-method, Wp-method, seeded random testing, and mutant evaluation.
"""

from app.conformance.mutants import run_test_suite
from app.conformance.test_generation import generate_tests

__all__ = ["generate_tests", "run_test_suite"]
