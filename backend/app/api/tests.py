from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.conformance import ConformanceError, generate_tests, run_test_suite
from app.fsm_core import FSMError
from app.models.fsm import GenerateTestsRequest, RunTestsRequest

router = APIRouter(prefix="/tests", tags=["tests"])


def _domain_error(e: Exception) -> HTTPException:
    message = getattr(e, "message", str(e))
    errors = getattr(e, "errors", [message])
    return HTTPException(status_code=400, detail={"message": message, "errors": errors})


@router.post("/generate")
def generate_tests_endpoint(req: GenerateTestsRequest) -> dict:
    try:
        return generate_tests(req.machine, req.method, req.options)
    except (ConformanceError, FSMError) as e:
        raise _domain_error(e)


@router.post("/run")
def run_tests(req: RunTestsRequest) -> dict:
    try:
        tests = [t.model_dump() for t in req.tests]
        return run_test_suite(req.machine, tests, target=req.target)
    except (ConformanceError, FSMError) as e:
        raise _domain_error(e)
