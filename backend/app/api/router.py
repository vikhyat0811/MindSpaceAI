"""Central API router for MindSpaceAI."""

from fastapi import APIRouter

from .routes_digital_twin import router as digital_twin_router
from .routes_database import router as database_router
from .routes_eeg import router as eeg_router
from .routes_temporal import router as temporal_router
from .routes_virtual_environment import router as virtual_environment_router

api_router = APIRouter(prefix="/api")

api_router.include_router(eeg_router)
api_router.include_router(temporal_router)
api_router.include_router(digital_twin_router)
api_router.include_router(virtual_environment_router)
api_router.include_router(database_router)
