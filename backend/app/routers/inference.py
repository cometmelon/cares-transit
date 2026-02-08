"""
CARES-Transit - Inference API Router
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import torch

router = APIRouter()

# Model singleton
_model = None


def get_model():
    """Get or load the CAM-HAF model."""
    global _model
    if _model is None:
        try:
            import sys
            sys.path.append("../ml")
            from cam_haf import CAMHAFModel
            _model = CAMHAFModel()
            # Load weights if available
            # _model.load_state_dict(torch.load("models/cam_haf.pt"))
            _model.eval()
        except Exception as e:
            print(f"Model loading error: {e}")
            _model = "mock"
    return _model


class InferenceRequest(BaseModel):
    """Request model for inference."""
    user_id: str
    device_id: str
    rfid: Optional[Dict[str, Any]] = None
    ble: Optional[Dict[str, Any]] = None
    gps: Optional[Dict[str, Any]] = None
    imu: Optional[list] = None
    health: Optional[list] = None


class InferenceResponse(BaseModel):
    """Response model for inference."""
    boarding: Dict[str, Any]
    stop: Dict[str, Any]
    health: Dict[str, Any]
    alerts: list


@router.post("/predict", response_model=InferenceResponse)
async def predict(request: InferenceRequest):
    """Run CAM-HAF inference on sensor data."""
    model = get_model()
    
    # Mock response for development
    if model == "mock":
        return InferenceResponse(
            boarding={"prediction": 0, "label": "correct_bus", "confidence": 0.92},
            stop={"prediction": 1, "label": "approaching", "confidence": 0.85},
            health={"prediction": 0, "label": "normal", "confidence": 0.95},
            alerts=[]
        )
    
    try:
        # Prepare tensors
        imu_tensor = torch.tensor(request.imu or [[0]*6]*50, dtype=torch.float).unsqueeze(0)
        health_tensor = torch.tensor(
            [[h.get("hr", 75), h.get("spo2", 98)] for h in (request.health or [{"hr": 75, "spo2": 98}]*10)],
            dtype=torch.float
        ).unsqueeze(0)
        
        # Run inference
        with torch.no_grad():
            result = model.predict(
                imu_data=imu_tensor,
                health_data=health_tensor,
                batch_size=1
            )
        
        # Generate alerts if needed
        alerts = []
        if result["boarding"]["label"] == "wrong_bus":
            alerts.append({"type": "wrong_bus", "message": "Warning: This may not be your bus"})
        if result["stop"]["label"] == "arrived":
            alerts.append({"type": "stop_arrived", "message": "Your stop has arrived"})
        if result["health"]["prediction"] >= 3:
            alerts.append({"type": "health_warning", "message": "Health anomaly detected"})
        
        return InferenceResponse(
            boarding=result["boarding"],
            stop=result["stop"],
            health=result["health"],
            alerts=alerts
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")


@router.get("/status")
async def model_status():
    """Get model status."""
    model = get_model()
    return {
        "loaded": model != "mock" and model is not None,
        "type": "CAM-HAF",
        "device": "cpu"
    }
