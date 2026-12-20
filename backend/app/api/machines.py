from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.fsm_core import (
    FSMError,
    compose_machines,
    convert_machine,
    minimize_machine,
    simulate_machine,
    validate_machine,
)
from app.models.fsm import ComposeRequest, ConvertRequest, MachineRequest, SimulateRequest

router = APIRouter(prefix="/machines", tags=["machines"])


def _fsm_error(e: FSMError) -> HTTPException:
    return HTTPException(status_code=400, detail={"message": e.message, "errors": e.errors})


@router.post("/validate")
def validate(req: MachineRequest) -> dict:
    # validate_machine never raises for bad machine content; it reports.
    report = validate_machine(req.machine)
    # Add doc-friendly aliases while keeping core field names stable.
    report.setdefault("is_deterministic", report.get("deterministic"))
    report.setdefault("is_complete", report.get("complete"))
    return report


@router.post("/simulate")
def simulate(req: SimulateRequest) -> dict:
    try:
        return simulate_machine(req.machine, req.inputs)
    except FSMError as e:
        raise _fsm_error(e)


@router.post("/minimize")
def minimize(req: MachineRequest) -> dict:
    try:
        return minimize_machine(req.machine)
    except FSMError as e:
        raise _fsm_error(e)


@router.post("/convert")
def convert(req: ConvertRequest) -> dict:
    try:
        converted = convert_machine(req.machine, req.target_type, req.initial_output)
        return {"converted_machine": converted}
    except FSMError as e:
        raise _fsm_error(e)


@router.post("/compose")
def compose(req: ComposeRequest) -> dict:
    try:
        combined = compose_machines(req.machine_a, req.machine_b)
        return {"combined_machine": combined}
    except FSMError as e:
        raise _fsm_error(e)
