from __future__ import annotations

from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.plc import router as plc_router
from app.api.metrics import router as metrics_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(plc_router, prefix="/plc", tags=["plc"])
api_router.include_router(metrics_router, tags=["metrics"])
