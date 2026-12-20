from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.codegen import generate_c, generate_python
from app.fsm_core import FSMError
from app.models.fsm import GenerateTestsRequest, RunTestsRequest
from app.runtime import run_generated_c, run_generated_python, run_reference

router = APIRouter(prefix="/tests", tags=["tests"])


@router.post("/generate")
def generate_tests_endpoint(req: GenerateTestsRequest) -> dict:
    # Placeholder until Talha's conformance module is merged.
    # We keep the endpoint shape stable so frontend/integration can target it.
    try:
        # minimal validation via reference simulate path expectation is not enough;
        # just report not-implemented clearly.
        _ = req
        raise HTTPException(
            status_code=501,
            detail={
                "message": "Test generation (W/Wp/random) is owned by conformance module and not merged yet.",
                "errors": ["Conformance generator not available in this build."],
            },
        )
    except FSMError as e:
        raise HTTPException(status_code=400, detail={"message": e.message, "errors": e.errors})


@router.post("/run")
def run_tests(req: RunTestsRequest) -> dict:
    try:
        tests = [t.model_dump() for t in req.tests]
        target = req.target
        if target == "reference":
            return run_reference(req.machine, tests)
        if target == "python":
            gen = generate_python(req.machine)
            result = run_generated_python(req.machine, gen["code"], tests)
            result["generated"] = {"filename": gen["filename"]}
            return result
        if target in ("c_switch", "c_table"):
            style = "switch" if target == "c_switch" else "table"
            gen = generate_c(req.machine, style=style)
            result = run_generated_c(req.machine, gen["code"], tests)
            result["generated"] = {"filename": gen["filename"]}
            return result
        raise HTTPException(status_code=400, detail={"message": f"Unknown target {target!r}", "errors": [f"Unknown target {target!r}"]})
    except FSMError as e:
        raise HTTPException(status_code=400, detail={"message": e.message, "errors": e.errors})
