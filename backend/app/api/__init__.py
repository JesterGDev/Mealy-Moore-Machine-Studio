from fastapi import APIRouter

from .health import router as health_router
from .machines import router as machines_router
from .codegen import router as codegen_router
from .tests import router as tests_router

api_router = APIRouter(prefix="/api")
api_router.include_router(health_router)
api_router.include_router(machines_router)
api_router.include_router(codegen_router)
api_router.include_router(tests_router)
