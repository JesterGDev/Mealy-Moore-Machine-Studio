"""Placeholder tests for the runtime module (owned by Dawar Shaheer)."""

from typing import Any

import pytest

from app.runtime import compare_outputs, run_c_program, run_python_program


def test_runtime_placeholders_raise_not_implemented(
    sample_mealy_machine: dict[str, Any],
) -> None:
    with pytest.raises(NotImplementedError):
        run_c_program("int main(void) { return 0; }", sample_mealy_machine, [])
    with pytest.raises(NotImplementedError):
        run_python_program("pass", sample_mealy_machine, [])
    with pytest.raises(NotImplementedError):
        compare_outputs({"outputs": []}, {"outputs": []})
