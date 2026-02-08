"""
CARES-Transit - Sensors API Router
"""
from fastapi import APIRouter, HTTPException
from typing import List

from ..models import MultiModalSensorData, SensorDataBatch
from ..services import get_firebase_service, get_mqtt_service

router = APIRouter()


@router.post("/data")
async def receive_sensor_data(data: MultiModalSensorData):
    """Receive sensor data from edge device."""
    firebase = get_firebase_service()
    
    data_id = await firebase.store_sensor_data(
        device_id=data.device_id,
        data=data.model_dump(mode='json')
    )
    
    if data_id:
        return {"success": True, "data_id": data_id}
    raise HTTPException(status_code=500, detail="Failed to store data")


@router.post("/batch")
async def receive_batch_data(batch: SensorDataBatch):
    """Receive batch of sensor readings."""
    firebase = get_firebase_service()
    
    stored = 0
    for reading in batch.readings:
        data_id = await firebase.store_sensor_data(
            device_id=batch.device_id,
            data=reading.model_dump(mode='json')
        )
        if data_id:
            stored += 1
    
    return {"success": True, "stored": stored, "total": len(batch.readings)}


@router.get("/device/{device_id}")
async def get_device_data(device_id: str, limit: int = 100):
    """Get recent sensor data for a device."""
    firebase = get_firebase_service()
    data = await firebase.get_recent_sensor_data(device_id, limit)
    return {"device_id": device_id, "count": len(data), "data": data}


@router.post("/alert/{device_id}")
async def send_alert_to_device(device_id: str, alert: dict):
    """Send an alert to an edge device via MQTT."""
    mqtt = get_mqtt_service()
    success = await mqtt.publish_alert(device_id, alert)
    
    if success:
        return {"success": True, "message": f"Alert sent to {device_id}"}
    raise HTTPException(status_code=500, detail="Failed to send alert")
