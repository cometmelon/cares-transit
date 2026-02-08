"""
CARES-Transit Backend Services
"""
from .firebase_service import FirebaseService, get_firebase_service
from .mqtt_service import MQTTService, get_mqtt_service
from .user_profile_service import UserProfileService, get_user_service
from .route_preference_service import RoutePreferenceService, get_route_service
from .health_analysis_service import HealthAnalysisService, get_health_service

__all__ = [
    # Service classes
    "FirebaseService",
    "MQTTService",
    "UserProfileService",
    "RoutePreferenceService",
    "HealthAnalysisService",
    # Singleton getters
    "get_firebase_service",
    "get_mqtt_service",
    "get_user_service",
    "get_route_service",
    "get_health_service",
]
