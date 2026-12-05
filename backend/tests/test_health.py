"""Smoke tests for FastAPI health and placeholder routes."""

from typing import Any

from fastapi.testclient import TestClient


def test_health_endpoint_returns_ok(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "mealy-moore-studio-api",
        "version": "0.1.0",
    }


def test_placeholder_validate_returns_501(
    client: TestClient,
    sample_mealy_machine: dict[str, Any],
) -> None:
    response = client.post("/api/machines/validate", json={"machine": sample_mealy_machine})
    assert response.status_code == 501
    assert "not yet implemented" in response.json()["detail"].lower()


def test_placeholder_codegen_returns_501(
    client: TestClient,
    sample_moore_machine: dict[str, Any],
) -> None:
    response = client.post(
        "/api/codegen",
        json={"machine": sample_moore_machine, "language": "c", "style": "switch"},
    )
    assert response.status_code == 501
