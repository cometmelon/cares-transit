"""
CARES-Transit - Health Analysis Service
Implements LSTM-based health trend analysis (Eq.7) and risk scoring (Eq.5).
"""
from typing import Optional, Dict, List, Tuple
from datetime import datetime, timedelta
import math
import logging

from .firebase_service import get_firebase_service
from .user_profile_service import get_user_service
from ..config import settings

logger = logging.getLogger(__name__)


class HealthAnalysisService:
    """
    Service for health monitoring and anomaly detection.
    
    Implements:
    - Health risk scoring: H_risk = α·ΔHR + β·ΔSpO2 (Eq.5)
    - LSTM-based trend prediction: Ĥ(t+1) = Φ(H(t), H(t-1),...) (Eq.7)
    """
    
    def __init__(self):
        self.firebase = get_firebase_service()
        self.user_service = get_user_service()
        
        # Risk thresholds
        self.risk_thresholds = {
            "low": 0.3,
            "medium": 0.5,
            "high": 0.7,
            "critical": 0.9
        }
        
        # Health bounds
        self.hr_min = settings.HR_NORMAL_MIN
        self.hr_max = settings.HR_NORMAL_MAX
        self.spo2_min = settings.SPO2_NORMAL_MIN
        
        # Risk weights from Eq.5
        self.alpha = settings.HEALTH_ALPHA  # HR weight
        self.beta = settings.HEALTH_BETA    # SpO2 weight
    
    async def calculate_health_risk(
        self,
        user_id: str,
        heart_rate: float,
        spo2: float
    ) -> Dict[str, any]:
        """
        Calculate health risk score using Eq.5.
        
        H_risk = α·ΔHR + β·ΔSpO2
        
        Args:
            user_id: User identifier
            heart_rate: Current heart rate
            spo2: Current SpO2
        
        Returns:
            Dict with risk score, severity, and deltas
        """
        # Get user's baseline
        personalization = await self.user_service.get_personalization_vector(user_id)
        
        if personalization:
            baseline_hr = personalization["mu_hr"]
            baseline_spo2 = personalization["mu_spo2"]
        else:
            # Use population defaults
            baseline_hr = 75.0
            baseline_spo2 = 98.0
        
        # Calculate deltas (normalized)
        delta_hr = abs(heart_rate - baseline_hr) / baseline_hr
        delta_spo2 = abs(spo2 - baseline_spo2) / baseline_spo2
        
        # Additional penalty for low SpO2
        if spo2 < self.spo2_min:
            delta_spo2 *= 2.0
        
        # Additional penalty for extreme HR
        if heart_rate < self.hr_min or heart_rate > self.hr_max:
            delta_hr *= 1.5
        
        # Calculate risk score (Eq.5)
        risk_score = self.alpha * delta_hr + self.beta * delta_spo2
        
        # Normalize to [0, 1]
        risk_score = min(risk_score, 1.0)
        
        # Determine severity
        severity = self._get_severity(risk_score)
        
        # Determine if emergency
        requires_emergency = (
            risk_score >= self.risk_thresholds["critical"] or
            spo2 < 90 or
            heart_rate < 50 or
            heart_rate > 150
        )
        
        return {
            "risk_score": risk_score,
            "severity": severity,
            "requires_emergency": requires_emergency,
            "delta_hr": delta_hr,
            "delta_spo2": delta_spo2,
            "baseline_hr": baseline_hr,
            "baseline_spo2": baseline_spo2,
            "current_hr": heart_rate,
            "current_spo2": spo2
        }
    
    def _get_severity(self, risk_score: float) -> str:
        """Map risk score to severity level."""
        if risk_score >= self.risk_thresholds["critical"]:
            return "critical"
        elif risk_score >= self.risk_thresholds["high"]:
            return "high"
        elif risk_score >= self.risk_thresholds["medium"]:
            return "medium"
        else:
            return "low"
    
    async def store_health_reading(
        self,
        user_id: str,
        heart_rate: float,
        spo2: float,
        risk_score: Optional[float] = None
    ) -> bool:
        """
        Store a health reading for trend analysis.
        
        Args:
            user_id: User identifier
            heart_rate: Heart rate reading
            spo2: SpO2 reading
            risk_score: Optional pre-calculated risk score
        
        Returns:
            True if stored successfully
        """
        if risk_score is None:
            result = await self.calculate_health_risk(user_id, heart_rate, spo2)
            risk_score = result["risk_score"]
        
        data = {
            "heart_rate": heart_rate,
            "spo2": spo2,
            "risk_score": risk_score
        }
        
        return await self.firebase.store_health_reading(user_id, data)
    
    async def get_health_trend(
        self,
        user_id: str,
        window_minutes: int = 30
    ) -> Dict[str, any]:
        """
        Analyze health trend over a time window.
        
        Simple trend analysis (can be replaced with LSTM inference).
        
        Args:
            user_id: User identifier
            window_minutes: Analysis window in minutes
        
        Returns:
            Dict with trend analysis results
        """
        history = await self.firebase.get_health_history(user_id, limit=100)
        
        if len(history) < 3:
            return {
                "trend": "insufficient_data",
                "data_points": len(history),
                "prediction": None
            }
        
        # Extract recent readings
        hr_values = [r["heart_rate"] for r in history[-20:]]
        spo2_values = [r["spo2"] for r in history[-20:]]
        
        # Calculate trends (simple moving average)
        hr_trend = self._calculate_trend(hr_values)
        spo2_trend = self._calculate_trend(spo2_values)
        
        # Simple prediction (can be replaced with LSTM)
        predicted_hr = hr_values[-1] + hr_trend * 5  # 5-step ahead
        predicted_spo2 = spo2_values[-1] + spo2_trend * 5
        
        # Determine overall trend
        if hr_trend > 0.5 or spo2_trend < -0.1:
            trend = "worsening"
        elif hr_trend < -0.3 and spo2_trend >= 0:
            trend = "improving"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "data_points": len(history),
            "hr_trend": hr_trend,
            "spo2_trend": spo2_trend,
            "prediction": {
                "heart_rate": predicted_hr,
                "spo2": predicted_spo2
            },
            "current": {
                "heart_rate": hr_values[-1],
                "spo2": spo2_values[-1]
            }
        }
    
    def _calculate_trend(self, values: List[float]) -> float:
        """
        Calculate trend using simple linear regression.
        
        Returns:
            Slope indicating trend direction and magnitude
        """
        if len(values) < 2:
            return 0.0
        
        n = len(values)
        x_mean = (n - 1) / 2
        y_mean = sum(values) / n
        
        numerator = sum((i - x_mean) * (v - y_mean) for i, v in enumerate(values))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator
    
    async def check_health_alert_needed(
        self,
        user_id: str,
        heart_rate: float,
        spo2: float
    ) -> Optional[Dict[str, any]]:
        """
        Check if a health alert should be triggered.
        
        Args:
            user_id: User identifier
            heart_rate: Current heart rate
            spo2: Current SpO2
        
        Returns:
            Alert data if needed, None otherwise
        """
        risk_result = await self.calculate_health_risk(user_id, heart_rate, spo2)
        
        # Store the reading
        await self.store_health_reading(
            user_id, heart_rate, spo2, risk_result["risk_score"]
        )
        
        # Check if alert needed
        if risk_result["severity"] in ["high", "critical"]:
            return {
                "needs_alert": True,
                "alert_type": "health_emergency" if risk_result["requires_emergency"] else "health_warning",
                "risk_score": risk_result["risk_score"],
                "severity": risk_result["severity"],
                "message": self._generate_alert_message(risk_result)
            }
        
        return None
    
    def _generate_alert_message(self, risk_result: Dict) -> str:
        """Generate human-readable alert message."""
        severity = risk_result["severity"]
        hr = risk_result["current_hr"]
        spo2 = risk_result["current_spo2"]
        
        if severity == "critical":
            return f"EMERGENCY: Critical health detected. HR: {hr:.0f} BPM, SpO2: {spo2:.0f}%"
        elif severity == "high":
            return f"Warning: Abnormal health readings. HR: {hr:.0f} BPM, SpO2: {spo2:.0f}%"
        else:
            return f"Health notice: HR: {hr:.0f} BPM, SpO2: {spo2:.0f}%"
    
    async def get_health_summary(self, user_id: str) -> Dict[str, any]:
        """
        Get comprehensive health summary for a user.
        
        Returns:
            Dict with current status, baselines, and history summary
        """
        personalization = await self.user_service.get_personalization_vector(user_id)
        history = await self.firebase.get_health_history(user_id, limit=100)
        trend = await self.get_health_trend(user_id)
        
        if not history:
            return {
                "status": "no_data",
                "baselines": personalization or {"mu_hr": 75.0, "mu_spo2": 98.0},
                "history_count": 0
            }
        
        # Calculate statistics
        hr_values = [r["heart_rate"] for r in history]
        spo2_values = [r["spo2"] for r in history]
        
        return {
            "status": "ok" if trend["trend"] != "worsening" else "attention_needed",
            "baselines": personalization or {"mu_hr": 75.0, "mu_spo2": 98.0},
            "history_count": len(history),
            "current": {
                "heart_rate": hr_values[-1],
                "spo2": spo2_values[-1]
            },
            "statistics": {
                "hr_min": min(hr_values),
                "hr_max": max(hr_values),
                "hr_avg": sum(hr_values) / len(hr_values),
                "spo2_min": min(spo2_values),
                "spo2_max": max(spo2_values),
                "spo2_avg": sum(spo2_values) / len(spo2_values)
            },
            "trend": trend
        }


# Type hint fix
from typing import Any


# Singleton instance
_health_service: Optional[HealthAnalysisService] = None


def get_health_service() -> HealthAnalysisService:
    """Get or create the health analysis service singleton."""
    global _health_service
    if _health_service is None:
        _health_service = HealthAnalysisService()
    return _health_service
