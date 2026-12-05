"""Placeholder tests for the conformance module (owned by Talha Khan)."""

from typing import Any

import pytest

from app.conformance import generate_tests, run_test_suite


def test_conformance_placeholders_raise_not_implemented(
    sample_mealy_machine: dict[str, Any],
) -> None:
    with pytest.raises(NotImplementedError):
        generate_tests(sample_mealy_machine, method="w", options={"extra_states": 0})
    with pytest.raises(NotImplementedError):
        run_test_suite(sample_mealy_machine, tests=[], target="reference")
