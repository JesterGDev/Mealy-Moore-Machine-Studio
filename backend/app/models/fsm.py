"""Pydantic schemas for the FSM JSON v1 contract.

These models validate request/response payloads at the API boundary.
FSM algorithm logic lives in ``app.fsm_core`` and operates on plain dicts.
"""
from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class Position(BaseModel):
    model_config = ConfigDict(extra="forbid")
    x: float
    y: float


class State(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1)
    name: Optional[str] = None
    output: Optional[str] = None  # required for Moore, absent/None for Mealy
    position: Optional[Position] = None


class Transition(BaseModel):
    model_config = ConfigDict(extra="forbid")
    from_state: str = Field(alias="from", min_length=1)
    input: str = Field(min_length=1)
    to: str = Field(min_length=1)
    output: Optional[str] = None  # required for Mealy, absent/None for Moore


class FSMMachine(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)
    version: Optional[int] = 1
    name: Optional[str] = None
    type: Literal["mealy", "moore"]
    inputs: list[str]
    outputs: list[str]
    states: list[State]
    initial_state: str = Field(min_length=1)
    transitions: list[Transition]


# ---- request/response models ----

class MachineRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    machine: dict[str, Any]


class SimulateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    machine: dict[str, Any]
    inputs: list[str]


class ConvertRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    machine: dict[str, Any]
    target_type: Literal["mealy", "moore"]
    initial_output: Optional[str] = None


class ComposeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    machine_a: dict[str, Any]
    machine_b: dict[str, Any]


class CodegenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    machine: dict[str, Any]
    language: Literal["c", "python"]
    style: Optional[Literal["switch", "table"]] = "switch"


class TestCaseExpected(BaseModel):
    model_config = ConfigDict(extra="forbid")
    initial_output: Optional[str] = None
    outputs: list[str]


class TestCase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    inputs: list[str]
    expected: TestCaseExpected


class GenerateTestsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    machine: dict[str, Any]
    method: Literal["w", "wp", "random"]
    options: Optional[dict[str, Any]] = None


class RunTestsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    machine: dict[str, Any]
    tests: list[TestCase]
    target: Literal["reference", "python", "c_switch", "c_table"] = "reference"
