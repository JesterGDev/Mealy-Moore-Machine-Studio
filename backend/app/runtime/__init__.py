"""Execution runtime package (owned by Dawar Shaheer).

Compiles and runs generated C and Python programs and compares their outputs
against reference FSM traces.
"""

from app.runtime.runner import compare_outputs, run_c_program, run_python_program

__all__ = ["compare_outputs", "run_c_program", "run_python_program"]
