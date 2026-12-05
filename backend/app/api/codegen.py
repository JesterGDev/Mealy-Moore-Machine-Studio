"""Placeholder code generation endpoint (to be wired to codegen)."""

from fastapi import APIRouter, HTTPException, status

from app.models.fsm import CodegenRequest, CodegenResponse

router = APIRouter(tags=["codegen"])


@router.post("/codegen", response_model=CodegenResponse)
def generate_code_endpoint(_payload: CodegenRequest) -> CodegenResponse:
    """Generate C (switch/table) or Python source code from an FSM."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail=(
            "'codegen' is not yet implemented. "
            "Pending implementation in backend/app/codegen (Dawar)."
        ),
    )
