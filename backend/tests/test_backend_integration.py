import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.codegen import generate_c, generate_python
from app.main import app
from app.runtime.runner import run_generated_c, run_generated_python, run_reference

client = TestClient(app)

ROOT = Path(__file__).resolve().parents[2]
MEALY = json.loads((ROOT / "examples/mealy/simple_vending_machine.json").read_text())
MOORE = json.loads((ROOT / "examples/moore/simple_moore_example.json").read_text())

CONTROLLER_PAIRS = [
    ("examples/mealy/turnstile.json", "examples/mealy/turnstile.traces.json"),
    ("examples/mealy/sequence_detector_101.json", "examples/mealy/sequence_detector_101.traces.json"),
    ("examples/mealy/coffee_machine.json", "examples/mealy/coffee_machine.traces.json"),
    ("examples/moore/traffic_light.json", "examples/moore/traffic_light.traces.json"),
    ("examples/moore/door_controller.json", "examples/moore/door_controller.traces.json"),
    ("examples/moore/keypad_lock.json", "examples/moore/keypad_lock.traces.json"),
]


def test_health_and_root():
    root_res = client.get("/")
    assert root_res.status_code == 200
    assert root_res.json()["status"] == "ok"

    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "ok"


def test_machines_endpoints_end_to_end():
    val = client.post("/api/machines/validate", json={"machine": MEALY})
    assert val.status_code == 200
    vbody = val.json()
    assert vbody["valid"] is True
    assert vbody["deterministic"] is True
    assert vbody["complete"] is True

    sim = client.post("/api/machines/simulate", json={"machine": MEALY, "inputs": ["coin", "select"]})
    assert sim.status_code == 200
    assert sim.json()["outputs"] == ["ready", "dispense"]

    mini = client.post("/api/machines/minimize", json={"machine": MOORE})
    assert mini.status_code == 200
    assert mini.json()["minimized_state_count"] == 2

    conv = client.post("/api/machines/convert", json={"machine": MEALY, "target_type": "moore"})
    assert conv.status_code == 200
    assert conv.json()["converted_machine"]["type"] == "moore"

    comp = client.post("/api/machines/compose", json={"machine_a": MEALY, "machine_b": MEALY})
    assert comp.status_code == 200
    assert comp.json()["combined_machine"]["type"] == "mealy"


def test_codegen_endpoints_end_to_end():
    for lang, style, suffix in [
        ("c", "switch", "_switch.c"),
        ("c", "table", "_table.c"),
        ("python", None, ".py"),
    ]:
        payload = {"machine": MEALY, "language": lang}
        if style is not None:
            payload["style"] = style
        res = client.post("/api/codegen", json=payload)
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["filename"].endswith(suffix)
        assert len(body["code"]) > 0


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


def test_all_six_controllers_and_traces_across_all_targets():
    for machine_rel, traces_rel in CONTROLLER_PAIRS:
        machine = json.loads((ROOT / machine_rel).read_text(encoding="utf-8"))
        traces = json.loads((ROOT / traces_rel).read_text(encoding="utf-8"))["tests"]
        for target in ("reference", "python", "c_switch", "c_table"):
            res = client.post(
                "/api/tests/run",
                json={"machine": machine, "tests": traces, "target": target},
            )
            assert res.status_code == 200, f"{machine_rel} ({target}): {res.text}"
            body = res.json()
            assert body["failed"] == 0, f"{machine_rel} ({target}): {body['results']}"
            assert body["passed"] == len(traces)


def test_generate_and_run_conformance_all_targets():
    for machine in (MEALY, MOORE):
        for method in ("w", "wp", "random"):
            gen = client.post("/api/tests/generate", json={"machine": machine, "method": method, "options": {}})
            assert gen.status_code == 200, gen.text
            body = gen.json()
            assert body["total_tests"] == len(body["tests"]) > 0
            tests = body["tests"]
            for target in ("reference", "python", "c_switch", "c_table"):
                run = client.post("/api/tests/run", json={"machine": machine, "tests": tests, "target": target})
                assert run.status_code == 200, run.text
                assert run.json()["failed"] == 0, run.json()["results"]
                assert run.json()["passed"] == body["total_tests"]


def test_conformance_error_responses():
    bad = client.post("/api/tests/generate", json={"machine": MEALY, "method": "invalid", "options": {}})
    assert bad.status_code == 422
    bad_opt = client.post("/api/tests/generate", json={"machine": MEALY, "method": "random", "options": {"num_tests": -1}})
    assert bad_opt.status_code == 400
    assert "message" in bad_opt.json()["detail"]
    bad_target = client.post("/api/tests/run", json={"machine": MEALY, "tests": [], "target": "bogus"})
    assert bad_target.status_code == 422
