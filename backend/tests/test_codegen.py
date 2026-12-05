"""Placeholder tests for the codegen module (owned by Dawar Shaheer)."""

from typing import Any

import pytest

from app.codegen import generate_c, generate_python


def test_codegen_placeholders_raise_not_implemented(
    sample_mealy_machine: dict[str, Any],
) -> None:
    with pytest.raises(NotImplementedError):
        generate_c(sample_mealy_machine, style="switch")
    with pytest.raises(NotImplementedError):
        generate_python(sample_mealy_machine)
