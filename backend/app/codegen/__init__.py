"""Code generation package (owned by Dawar Shaheer).

Generates switch-based C, table-based C, and Python FSM implementations.
"""

from app.codegen.c_generator import generate_c
from app.codegen.python_generator import generate_python

__all__ = ["generate_c", "generate_python"]
