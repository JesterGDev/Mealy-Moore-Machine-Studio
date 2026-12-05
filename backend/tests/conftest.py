"""Shared pytest fixtures for backend tests."""

import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import app

REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLES_DIR = REPO_ROOT / "examples"


@pytest.fixture
def client() -> TestClient:
    """Return a FastAPI TestClient for API smoke tests."""
    return TestClient(app)


@pytest.fixture
def sample_mealy_machine() -> dict[str, Any]:
    """Load the starter Mealy machine example JSON."""
    path = EXAMPLES_DIR / "mealy" / "simple_vending_machine.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def sample_moore_machine() -> dict[str, Any]:
    """Load the starter Moore machine example JSON."""
    path = EXAMPLES_DIR / "moore" / "simple_moore_example.json"
    return json.loads(path.read_text(encoding="utf-8"))
