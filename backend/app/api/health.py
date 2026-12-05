"""Health check endpoint."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return service status so frontend and local checks can verify the API is running."""
    return {
        "status": "ok",
        "service": "mealy-moore-studio-api",
        "version": "0.1.0",
    }
