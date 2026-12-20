from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.codegen import generate_c, generate_python
from app.fsm_core import FSMError
from app.models.fsm import CodegenRequest

router = APIRouter(tags=["codegen"])


@router.post("/codegen")
def codegen(req: CodegenRequest) -> dict:
    try:
        if req.language == "python":
            return generate_python(req.machine)
        # c
        style = req.style or "switch"
        return generate_c(req.machine, style=style)
    except FSMError as e:
        raise HTTPException(status_code=400, detail={"message": e.message, "errors": e.errors})
