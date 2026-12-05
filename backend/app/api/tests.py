"""Placeholder conformance testing endpoints (to be wired to conformance & runtime)."""

from fastapi import APIRouter, HTTPException, status

from app.models.fsm import (
    TestGenerateRequest,
    TestGenerateResponse,
    TestRunRequest,
    TestRunResponse,
)

router = APIRouter(tags=["tests"])


@router.post("/generate", response_model=TestGenerateResponse)
def generate_tests_endpoint(_payload: TestGenerateRequest) -> TestGenerateResponse:
    """Generate W-method, Wp-method, or seeded random conformance tests."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail=(
            "'generate_tests' is not yet implemented. "
            "Pending implementation in backend/app/conformance (Talha)."
        ),
    )


@router.post("/run", response_model=TestRunResponse)
def run_tests_endpoint(_payload: TestRunRequest) -> TestRunResponse:
    """Execute conformance tests against reference, Python, or C targets."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail=(
            "'run_test_suite' is not yet implemented. "
            "Pending integration between backend/app/conformance (Talha) and backend/app/runtime (Dawar)."
        ),
    )
