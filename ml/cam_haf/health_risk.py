"""
CARES-Transit - Health Risk Scorer
Implements rule-based health risk calculation (Eq.5).
"""
import torch
import torch.nn as nn
from typing import Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class HealthThresholds:
    """Configurable health thresholds."""
    hr_min: float = 60.0
    hr_max: float = 100.0
    spo2_min: float = 95.0
    
    # Emergency thresholds
    hr_critical_low: float = 50.0
    hr_critical_high: float = 150.0
    spo2_critical: float = 90.0


class HealthRiskScorer(nn.Module):
    """
    Health risk scorer implementing Eq.5:
    H_risk = α · ΔHR + β · ΔSpO2
    
    Also provides neural network-based risk refinement.
    """
    
    def __init__(
        self,
        alpha: float = 0.6,
        beta: float = 0.4,
        thresholds: Optional[HealthThresholds] = None,
        use_neural_refinement: bool = False,
        hidden_dim: int = 16
    ):
        super().__init__()
        
        self.alpha = nn.Parameter(torch.tensor(alpha), requires_grad=False)
        self.beta = nn.Parameter(torch.tensor(beta), requires_grad=False)
        self.thresholds = thresholds or HealthThresholds()
        
        self.use_neural_refinement = use_neural_refinement
        
        if use_neural_refinement:
            # Neural network for risk refinement
            self.refiner = nn.Sequential(
                nn.Linear(6, hidden_dim),  # HR, SpO2, Δ_HR, Δ_SpO2, baseline_HR, baseline_SpO2
                nn.ReLU(),
                nn.Linear(hidden_dim, 1),
                nn.Sigmoid()
            )
    
    def forward(
        self,
        heart_rate: torch.Tensor,
        spo2: torch.Tensor,
        baseline_hr: torch.Tensor,
        baseline_spo2: torch.Tensor
    ) -> Dict[str, torch.Tensor]:
        """
        Calculate health risk score.
        
        Args:
            heart_rate: (batch,) Current heart rate
            spo2: (batch,) Current SpO2
            baseline_hr: (batch,) Baseline heart rate (μ_HR)
            baseline_spo2: (batch,) Baseline SpO2 (μ_SpO2)
        
        Returns:
            Dict with risk_score, deltas, and severity
        """
        # Calculate normalized deltas
        delta_hr = torch.abs(heart_rate - baseline_hr) / baseline_hr
        delta_spo2 = torch.abs(spo2 - baseline_spo2) / baseline_spo2
        
        # Apply penalties for out-of-range values
        hr_penalty = self._calculate_hr_penalty(heart_rate)
        spo2_penalty = self._calculate_spo2_penalty(spo2)
        
        delta_hr = delta_hr * (1 + hr_penalty)
        delta_spo2 = delta_spo2 * (1 + spo2_penalty)
        
        # Calculate base risk score (Eq.5)
        risk_score = self.alpha * delta_hr + self.beta * delta_spo2
        
        # Optionally refine with neural network
        if self.use_neural_refinement:
            refinement_input = torch.stack([
                heart_rate / 100,  # Normalize
                spo2 / 100,
                delta_hr,
                delta_spo2,
                baseline_hr / 100,
                baseline_spo2 / 100
            ], dim=-1)
            refinement = self.refiner(refinement_input).squeeze(-1)
            risk_score = 0.7 * risk_score + 0.3 * refinement
        
        # Clamp to [0, 1]
        risk_score = torch.clamp(risk_score, 0.0, 1.0)
        
        # Determine severity
        severity = self._get_severity(risk_score)
        
        # Check for emergency
        is_emergency = self._check_emergency(heart_rate, spo2, risk_score)
        
        return {
            "risk_score": risk_score,
            "delta_hr": delta_hr,
            "delta_spo2": delta_spo2,
            "severity": severity,
            "is_emergency": is_emergency
        }
    
    def _calculate_hr_penalty(self, heart_rate: torch.Tensor) -> torch.Tensor:
        """Calculate penalty for out-of-range heart rate."""
        penalty = torch.zeros_like(heart_rate)
        
        # Low HR penalty
        low_mask = heart_rate < self.thresholds.hr_min
        penalty = torch.where(
            low_mask,
            (self.thresholds.hr_min - heart_rate) / self.thresholds.hr_min,
            penalty
        )
        
        # High HR penalty
        high_mask = heart_rate > self.thresholds.hr_max
        penalty = torch.where(
            high_mask,
            (heart_rate - self.thresholds.hr_max) / self.thresholds.hr_max,
            penalty
        )
        
        return penalty
    
    def _calculate_spo2_penalty(self, spo2: torch.Tensor) -> torch.Tensor:
        """Calculate penalty for low SpO2."""
        penalty = torch.zeros_like(spo2)
        
        low_mask = spo2 < self.thresholds.spo2_min
        penalty = torch.where(
            low_mask,
            (self.thresholds.spo2_min - spo2) / self.thresholds.spo2_min * 2,  # Higher weight for SpO2
            penalty
        )
        
        return penalty
    
    def _get_severity(self, risk_score: torch.Tensor) -> torch.Tensor:
        """
        Map risk scores to severity levels.
        
        Returns:
            Tensor of integers: 0=low, 1=medium, 2=high, 3=critical
        """
        severity = torch.zeros_like(risk_score, dtype=torch.long)
        
        severity = torch.where(risk_score >= 0.3, torch.ones_like(severity), severity)
        severity = torch.where(risk_score >= 0.5, torch.full_like(severity, 2), severity)
        severity = torch.where(risk_score >= 0.7, torch.full_like(severity, 3), severity)
        
        return severity
    
    def _check_emergency(
        self,
        heart_rate: torch.Tensor,
        spo2: torch.Tensor,
        risk_score: torch.Tensor
    ) -> torch.Tensor:
        """Check if emergency conditions are met."""
        emergency = torch.zeros_like(risk_score, dtype=torch.bool)
        
        # Critical risk score
        emergency = emergency | (risk_score >= 0.9)
        
        # Critical HR
        emergency = emergency | (heart_rate < self.thresholds.hr_critical_low)
        emergency = emergency | (heart_rate > self.thresholds.hr_critical_high)
        
        # Critical SpO2
        emergency = emergency | (spo2 < self.thresholds.spo2_critical)
        
        return emergency


def calculate_health_risk_simple(
    heart_rate: float,
    spo2: float,
    baseline_hr: float = 75.0,
    baseline_spo2: float = 98.0,
    alpha: float = 0.6,
    beta: float = 0.4
) -> Dict[str, float]:
    """
    Simple health risk calculation without PyTorch.
    
    Returns:
        Dict with risk_score, delta_hr, delta_spo2, severity
    """
    delta_hr = abs(heart_rate - baseline_hr) / baseline_hr
    delta_spo2 = abs(spo2 - baseline_spo2) / baseline_spo2
    
    # Apply penalties
    if heart_rate < 60 or heart_rate > 100:
        delta_hr *= 1.5
    if spo2 < 95:
        delta_spo2 *= 2.0
    
    risk_score = alpha * delta_hr + beta * delta_spo2
    risk_score = min(risk_score, 1.0)
    
    # Severity
    if risk_score >= 0.7:
        severity = "critical"
    elif risk_score >= 0.5:
        severity = "high"
    elif risk_score >= 0.3:
        severity = "medium"
    else:
        severity = "low"
    
    # Emergency check
    is_emergency = (
        risk_score >= 0.9 or
        heart_rate < 50 or heart_rate > 150 or
        spo2 < 90
    )
    
    return {
        "risk_score": risk_score,
        "delta_hr": delta_hr,
        "delta_spo2": delta_spo2,
        "severity": severity,
        "is_emergency": is_emergency
    }
