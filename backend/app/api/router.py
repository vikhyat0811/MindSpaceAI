"""Central API router for MindSpaceAI."""

from fastapi import APIRouter

from .routes_auth import router as auth_router
from .routes_digital_twin import router as digital_twin_router
from .routes_database import router as database_router
from .routes_eeg import router as eeg_router
from .routes_temporal import router as temporal_router
from .routes_virtual_environment import router as virtual_environment_router
from .routes_virtual_rooms import router as virtual_rooms_router, twins_router as room_twins_router
from .routes_room_analysis import router as room_analysis_router

api_router = APIRouter(prefix="/api")

api_router.include_router(auth_router)
api_router.include_router(eeg_router)
api_router.include_router(temporal_router)
api_router.include_router(digital_twin_router)
api_router.include_router(virtual_environment_router)
api_router.include_router(virtual_rooms_router)
api_router.include_router(room_twins_router)
api_router.include_router(room_analysis_router)
api_router.include_router(database_router)
