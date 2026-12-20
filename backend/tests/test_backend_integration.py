import json
from pathlib import Path

from app.codegen import generate_c, generate_python
from app.runtime.runner import run_generated_c, run_generated_python, run_reference

ROOT = Path(__file__).resolve().parents[2]
MEALY = json.loads((ROOT / "examples/mealy/simple_vending_machine.json").read_text())
MOORE = json.loads((ROOT / "examples/moore/simple_moore_example.json").read_text())


def test_reference_sim():
    r = run_reference(MEALY, [{"id": "t1", "inputs": ["coin", "select"], "expected": {"initial_output": None, "outputs": ["ready", "dispense"]}}])
    assert r["failed"] == 0 and r["passed"] == 1


def test_python_codegen_runs():
    gen = generate_python(MOORE)
    r = run_generated_python(MOORE, gen["code"], [{"id": "t1", "inputs": ["start", "stop"], "expected": {"initial_output": "idle", "outputs": ["running", "idle"]}}])
    assert r["failed"] == 0


def test_c_codegen_compiles_and_runs_both_styles():
    for style in ("switch", "table"):
        gen = generate_c(MEALY, style=style)
        r = run_generated_c(MEALY, gen["code"], [{"id": "t1", "inputs": ["coin", "select"], "expected": {"initial_output": None, "outputs": ["ready", "dispense"]}}])
        assert r["failed"] == 0, r["results"]
        gen = generate_c(MOORE, style=style)
        r = run_generated_c(MOORE, gen["code"], [{"id": "t1", "inputs": ["start", "stop"], "expected": {"initial_output": "idle", "outputs": ["running", "idle"]}}])
        assert r["failed"] == 0, r["results"]
