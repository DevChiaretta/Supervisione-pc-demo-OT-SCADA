from __future__ import annotations

from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel

from app.services.fake_plc_service import PlcQuality

router = APIRouter()


class MetricsResponse(BaseModel):
    uptime_seconds: int
    polls_total: int
    errors_total: int
    last_ok_timestamp: str | None
    last_bad_timestamp: str | None
    current_quality: PlcQuality
    last_value: int | None


def _svc(request: Request):
    svc = getattr(request.app.state, "plc_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="PLC service not available")
    return svc


@router.get("/metrics", response_model=MetricsResponse)
def metrics(request: Request):
    m = _svc(request).get_metrics()
    return MetricsResponse(**m)
