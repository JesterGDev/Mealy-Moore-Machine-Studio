"""Placeholder machine operation endpoints (to be wired to fsm_core)."""

from fastapi import APIRouter, HTTPException, status

from app.models.fsm import (
    ComposeRequest,
    ComposeResponse,
    ConvertRequest,
    ConvertResponse,
    MachineRequest,
    MinimizeResponse,
    SimulateRequest,
    SimulateResponse,
    ValidationResponse,
)

router = APIRouter(tags=["machines"])


def _not_implemented(operation: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail=(
            f"'{operation}' is not yet implemented. "
            "Pending integration with backend/app/fsm_core (Minahil) and team sign-off on docs/api-contract.md."
        ),
    )


@router.post("/validate", response_model=ValidationResponse)
def validate_machine_endpoint(_payload: MachineRequest) -> ValidationResponse:
    """Validate machine structure, determinism, and completeness."""
    raise _not_implemented("validate_machine")


@router.post("/simulate", response_model=SimulateResponse)
def simulate_machine_endpoint(_payload: SimulateRequest) -> SimulateResponse:
    """Simulate an input sequence on a Mealy or Moore machine."""
    raise _not_implemented("simulate_machine")


@router.post("/minimize", response_model=MinimizeResponse)
def minimize_machine_endpoint(_payload: MachineRequest) -> MinimizeResponse:
    """Minimize a machine using partition refinement."""
    raise _not_implemented("minimize_machine")


@router.post("/convert", response_model=ConvertResponse)
def convert_machine_endpoint(_payload: ConvertRequest) -> ConvertResponse:
    """Convert between Mealy and Moore representations."""
    raise _not_implemented("convert_machine")


@router.post("/compose", response_model=ComposeResponse)
def compose_machines_endpoint(_payload: ComposeRequest) -> ComposeResponse:
    """Perform synchronous composition of two compatible machines."""
    raise _not_implemented("compose_machines")
