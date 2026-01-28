from __future__ import annotations

from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel, Field

from app.services.fake_plc_service import PlcSnapshot, PlcQuality

router = APIRouter()


class SnapshotResponse(BaseModel):
    value: int | None
    timestamp: str
    quality: PlcQuality
    error: str | None


class ActionResponse(BaseModel):
    status: str = Field(..., examples=["ok"])


def _svc(request: Request):
    svc = getattr(request.app.state, "plc_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="PLC service not available")
    return svc


@router.get("/snapshot", response_model=SnapshotResponse)
def get_snapshot(request: Request):
    snap: PlcSnapshot = _svc(request).get_snapshot()
    return SnapshotResponse(
        value=snap.value,
        timestamp=snap.timestamp,
        quality=snap.quality,
        error=snap.error,
    )


@router.post("/reset-error", response_model=ActionResponse)
def reset_error(request: Request):
    _svc(request).reset_error()
    return ActionResponse(status="ok")


@router.post("/start", response_model=ActionResponse)
def start_plc(request: Request):
    _svc(request).start()
    return ActionResponse(status="ok")


@router.post("/stop", response_model=ActionResponse)
def stop_plc(request: Request):
    _svc(request).stop()
    return ActionResponse(status="ok")
