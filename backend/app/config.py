"""
CARES-Transit Backend Configuration
"""
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App settings
    APP_NAME: str = "CARES-Transit API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Firebase settings
    FIREBASE_CREDENTIALS_PATH: Optional[str] = None
    FIREBASE_DATABASE_URL: Optional[str] = None
    
    # MQTT settings
    MQTT_BROKER_HOST: str = "localhost"
    MQTT_BROKER_PORT: int = 1883
    MQTT_USERNAME: Optional[str] = None
    MQTT_PASSWORD: Optional[str] = None
    
    # MQTT Topics
    MQTT_TOPIC_SENSOR: str = "cares/sensor/{device_id}"
    MQTT_TOPIC_ALERT: str = "cares/alert/{device_id}"
    MQTT_TOPIC_HEALTH: str = "cares/health/{device_id}"
    
    # CAM-HAF Model settings
    MODEL_PATH: str = "models/cam_haf.pt"
    INFERENCE_DEVICE: str = "cpu"
    
    # Health thresholds
    HR_NORMAL_MIN: int = 60
    HR_NORMAL_MAX: int = 100
    SPO2_NORMAL_MIN: int = 95
    
    # Alert weights (Eq.5: H_risk = α·ΔHR + β·ΔSpO2)
    HEALTH_ALPHA: float = 0.6
    HEALTH_BETA: float = 0.4
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
