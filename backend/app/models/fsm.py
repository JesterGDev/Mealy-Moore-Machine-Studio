"""DRAFT Pydantic models for the shared FSM JSON format and API contracts.

NOTE: These models reflect Section 4 of Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx.
Fields marked as DRAFT extensions (such as `position` for editor coordinates and detailed
validation issue objects) are awaiting team review (target: 7-9 December 2026).
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class PositionModel(BaseModel):
    """Optional canvas coordinates for the React Flow editor (DRAFT UI extension)."""

    x: float
    y: float


class StateModel(BaseModel):
    """A single state in a Mealy or Moore finite-state machine."""

    id: str = Field(..., min_length=1, description="Unique state identifier, e.g. 'S0'.")
    name: str = Field(..., min_length=1, description="Human-readable state label.")
    output: str | None = Field(
        default=None,
        description="Output symbol associated with this state (required for Moore machines).",
    )
    position: PositionModel | None = Field(
        default=None,
        description="DRAFT optional editor layout position; ignored by core algorithms.",
    )


class TransitionModel(BaseModel):
    """A directed transition between two states on a single input symbol."""

    model_config = ConfigDict(populate_by_name=True)

    from_state: str = Field(
        ...,
        alias="from",
        min_length=1,
        description="Source state ID.",
    )
    input: str = Field(..., min_length=1, description="Input symbol triggering the transition.")
    to: str = Field(..., min_length=1, description="Destination state ID.")
    output: str | None = Field(
        default=None,
        description="Output symbol produced by this transition (required for Mealy machines).",
    )


class FSMMachine(BaseModel):
    """Shared FSM JSON v1 representation used across frontend, backend, codegen, and tests."""

    version: int = Field(default=1, ge=1)
    name: str = Field(..., min_length=1)
    type: Literal["mealy", "moore"]
    inputs: list[str]
    outputs: list[str]
    states: list[StateModel]
    initial_state: str = Field(..., min_length=1)
    transitions: list[TransitionModel]


class MachineRequest(BaseModel):
    """Generic request wrapper containing an FSM machine payload."""

    machine: FSMMachine


class ValidationIssue(BaseModel):
    """DRAFT structured error or warning returned by machine validation."""

    code: str = Field(..., description="Machine-readable rule identifier, e.g. 'MISSING_TRANSITION'.")
    message: str = Field(..., description="Plain-language explanation for the user.")
    location: str | None = Field(default=None, description="Optional state/transition reference.")


class ValidationResponse(BaseModel):
    """Response from POST /api/machines/validate (DRAFT)."""

    valid: bool
    is_deterministic: bool
    is_complete: bool
    errors: list[ValidationIssue] = Field(default_factory=list)
    warnings: list[ValidationIssue] = Field(default_factory=list)


class SimulateRequest(BaseModel):
    """Request for POST /api/machines/simulate."""

    machine: FSMMachine
    inputs: list[str]


class SimulateResponse(BaseModel):
    """Response from POST /api/machines/simulate following the shared output convention."""

    states: list[str]
    initial_output: str | None
    outputs: list[str]
    final_state: str


class MinimizeResponse(BaseModel):
    """Response from POST /api/machines/minimize (DRAFT)."""

    minimized_machine: FSMMachine
    original_state_count: int
    minimized_state_count: int


class ConvertRequest(BaseModel):
    """Request for POST /api/machines/convert."""

    machine: FSMMachine
    target_type: Literal["mealy", "moore"]


class ConvertResponse(BaseModel):
    """Response from POST /api/machines/convert (DRAFT)."""

    converted_machine: FSMMachine


class ComposeRequest(BaseModel):
    """Request for POST /api/machines/compose."""

    machine_a: FSMMachine
    machine_b: FSMMachine


class ComposeResponse(BaseModel):
    """Response from POST /api/machines/compose (DRAFT)."""

    combined_machine: FSMMachine


class CodegenRequest(BaseModel):
    """Request for POST /api/codegen (DRAFT)."""

    machine: FSMMachine
    language: Literal["c", "python"]
    style: Literal["switch", "table"] | None = Field(
        default=None,
        description="Required when language is 'c'; ignored for 'python'.",
    )


class CodegenResponse(BaseModel):
    """Response from POST /api/codegen (DRAFT)."""

    code: str
    filename: str
    warnings: list[str] = Field(default_factory=list)


class TestExpected(BaseModel):
    """Expected output trace for a single conformance test case."""

    initial_output: str | None = None
    outputs: list[str]


class TestCase(BaseModel):
    """A single conformance test case using the shared simulation output convention."""

    id: str
    inputs: list[str]
    expected: TestExpected


class TestGenerateRequest(BaseModel):
    """Request for POST /api/tests/generate (DRAFT)."""

    machine: FSMMachine
    method: Literal["w", "wp", "random"]
    options: dict[str, Any] = Field(
        default_factory=dict,
        description="Method options such as extra_states (m), num_tests, max_length, or seed.",
    )


class TestGenerateResponse(BaseModel):
    """Response from POST /api/tests/generate (DRAFT)."""

    tests: list[TestCase]
    total_tests: int
    warnings: list[str] = Field(default_factory=list)


class TestRunRequest(BaseModel):
    """Request for POST /api/tests/run (DRAFT)."""

    machine: FSMMachine
    tests: list[TestCase]
    target: Literal["reference", "python", "c_switch", "c_table"]


class TestCaseResult(BaseModel):
    """Per-test execution result (DRAFT)."""

    id: str
    passed: bool
    expected: TestExpected
    actual: TestExpected | None = None
    error: str | None = None


class TestRunResponse(BaseModel):
    """Response from POST /api/tests/run (DRAFT)."""

    passed: int
    failed: int
    results: list[TestCaseResult]
