"""
CARES-Transit CAM-HAF Algorithm
"""
from .feature_extractors import (
    RFIDExtractor, BLEExtractor, GPSExtractor, 
    IMUExtractor, HealthExtractor, MultiModalFeatureExtractor
)
from .encoder import MultiModalEncoder, ContextEncoder
from .classifiers import (
    BoardingClassifier, StopProximityClassifier, 
    HealthRiskClassifier, MultiTaskClassifier,
    BOARDING_LABELS, STOP_LABELS, HEALTH_LABELS
)
from .health_risk import HealthRiskScorer, calculate_health_risk_simple
from .personalization import PersonalizationModule
from .model import CAMHAFModel, load_model

__all__ = [
    "RFIDExtractor", "BLEExtractor", "GPSExtractor",
    "IMUExtractor", "HealthExtractor", "MultiModalFeatureExtractor",
    "MultiModalEncoder", "ContextEncoder",
    "BoardingClassifier", "StopProximityClassifier",
    "HealthRiskClassifier", "MultiTaskClassifier",
    "BOARDING_LABELS", "STOP_LABELS", "HEALTH_LABELS",
    "HealthRiskScorer", "calculate_health_risk_simple",
    "PersonalizationModule",
    "CAMHAFModel", "load_model"
]
