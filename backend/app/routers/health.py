"""
CARES-Transit - Health API Router
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from ..services import get_health_service, get_user_service

router = APIRouter()


class HealthReading(BaseModel):
    """Health reading input."""
    user_id: str
    heart_rate: float
    spo2: float


@router.post("/risk")
async def calculate_risk(reading: HealthReading):
    """Calculate health risk score (Eq.5)."""
    service = get_health_service()
    
    result = await service.calculate_health_risk(
        user_id=reading.user_id,
        heart_rate=reading.heart_rate,
        spo2=reading.spo2
    )
    
    return result


@router.post("/check")
async def check_health_alert(reading: HealthReading):
    """Check if health alert is needed."""
    service = get_health_service()
    
    alert = await service.check_health_alert_needed(
        user_id=reading.user_id,
        heart_rate=reading.heart_rate,
        spo2=reading.spo2
    )
    
    return {"needs_alert": alert is not None, "alert": alert}


@router.get("/trend/{user_id}")
async def get_health_trend(user_id: str, window_minutes: int = 30):
    """Get health trend analysis."""
    service = get_health_service()
    return await service.get_health_trend(user_id, window_minutes)


@router.get("/summary/{user_id}")
async def get_health_summary(user_id: str):
    """Get comprehensive health summary."""
    service = get_health_service()
    return await service.get_health_summary(user_id)


@router.post("/baseline/{user_id}")
async def update_baseline(user_id: str, heart_rate: float, spo2: float):
    """Update user's health baseline."""
    user_service = get_user_service()
    
    success = await user_service.update_health_baseline(
        user_id=user_id,
        heart_rate=heart_rate,
        spo2=spo2
    )
    
    if success:
        return {"success": True, "message": "Baseline updated"}
    raise HTTPException(status_code=500, detail="Failed to update baseline")
