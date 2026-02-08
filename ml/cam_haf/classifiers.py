"""
CARES-Transit - CAM-HAF Classifiers
Implements boarding and stop proximity classifiers (Eq.13).
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Tuple, Optional


class BoardingClassifier(nn.Module):
    """
    Classifier for boarding correctness prediction.
    Implements: P_b = Softmax(W_b · h + b_b) (Eq.13)
    
    Predicts:
    - Correct bus (user should board)
    - Wrong bus (user should not board)
    - Uncertain (need more information)
    """
    
    def __init__(
        self,
        latent_dim: int = 64,
        num_classes: int = 3  # correct, wrong, uncertain
    ):
        super().__init__()
        
        self.classifier = nn.Linear(latent_dim, num_classes)
        self.num_classes = num_classes
    
    def forward(self, h: torch.Tensor) -> torch.Tensor:
        """
        Predict boarding correctness probabilities.
        
        Args:
            h: (batch, latent_dim) Latent state from encoder
        
        Returns:
            P_b: (batch, num_classes) Softmax probabilities
        """
        logits = self.classifier(h)
        return F.softmax(logits, dim=-1)
    
    def predict(self, h: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Get predictions with confidence scores.
        
        Returns:
            predictions: (batch,) Predicted class indices
            confidences: (batch,) Confidence scores
        """
        probs = self.forward(h)
        confidences, predictions = probs.max(dim=-1)
        return predictions, confidences


class StopProximityClassifier(nn.Module):
    """
    Classifier for stop proximity prediction.
    Implements: P_s = Softmax(W_s · h + b_s) (Eq.13)
    
    Predicts:
    - Not approaching (far from destination)
    - Approaching (getting close)
    - Arrived (at destination)
    - Passed (missed the stop)
    """
    
    def __init__(
        self,
        latent_dim: int = 64,
        num_classes: int = 4  # not_approaching, approaching, arrived, passed
    ):
        super().__init__()
        
        self.classifier = nn.Linear(latent_dim, num_classes)
        self.num_classes = num_classes
    
    def forward(self, h: torch.Tensor) -> torch.Tensor:
        """
        Predict stop proximity probabilities.
        
        Args:
            h: (batch, latent_dim) Latent state from encoder
        
        Returns:
            P_s: (batch, num_classes) Softmax probabilities
        """
        logits = self.classifier(h)
        return F.softmax(logits, dim=-1)
    
    def predict(self, h: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Get predictions with confidence scores.
        
        Returns:
            predictions: (batch,) Predicted class indices
            confidences: (batch,) Confidence scores
        """
        probs = self.forward(h)
        confidences, predictions = probs.max(dim=-1)
        return predictions, confidences


class HealthRiskClassifier(nn.Module):
    """
    Classifier for health risk level prediction.
    Complements the rule-based health risk scorer.
    
    Predicts:
    - Normal (no concern)
    - Low risk (minor deviation)
    - Medium risk (attention needed)
    - High risk (alert required)
    - Critical (emergency)
    """
    
    def __init__(
        self,
        latent_dim: int = 64,
        num_classes: int = 5
    ):
        super().__init__()
        
        self.classifier = nn.Sequential(
            nn.Linear(latent_dim, 32),
            nn.ReLU(),
            nn.Linear(32, num_classes)
        )
        self.num_classes = num_classes
    
    def forward(self, h: torch.Tensor) -> torch.Tensor:
        """
        Predict health risk level probabilities.
        
        Args:
            h: (batch, latent_dim) Latent state from encoder
        
        Returns:
            P_health: (batch, num_classes) Softmax probabilities
        """
        logits = self.classifier(h)
        return F.softmax(logits, dim=-1)
    
    def predict(self, h: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Get predictions with confidence scores.
        """
        probs = self.forward(h)
        confidences, predictions = probs.max(dim=-1)
        return predictions, confidences


class MultiTaskClassifier(nn.Module):
    """
    Combined multi-task classifier for all three prediction tasks.
    Shares the latent representation and performs joint prediction.
    """
    
    def __init__(
        self,
        latent_dim: int = 64,
        num_boarding_classes: int = 3,
        num_stop_classes: int = 4,
        num_health_classes: int = 5
    ):
        super().__init__()
        
        # Shared processing layer
        self.shared = nn.Sequential(
            nn.Linear(latent_dim, latent_dim),
            nn.ReLU(),
            nn.Dropout(0.1)
        )
        
        # Task-specific heads
        self.boarding_classifier = BoardingClassifier(latent_dim, num_boarding_classes)
        self.stop_classifier = StopProximityClassifier(latent_dim, num_stop_classes)
        self.health_classifier = HealthRiskClassifier(latent_dim, num_health_classes)
    
    def forward(self, h: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Predict all three tasks jointly.
        
        Args:
            h: (batch, latent_dim) Latent state from encoder
        
        Returns:
            P_b: (batch, num_boarding_classes) Boarding probabilities
            P_s: (batch, num_stop_classes) Stop proximity probabilities
            P_health: (batch, num_health_classes) Health risk probabilities
        """
        h_shared = self.shared(h)
        
        P_b = self.boarding_classifier(h_shared)
        P_s = self.stop_classifier(h_shared)
        P_health = self.health_classifier(h_shared)
        
        return P_b, P_s, P_health
    
    def predict_all(self, h: torch.Tensor) -> dict:
        """
        Get all predictions with confidence scores.
        
        Returns:
            Dict with predictions and confidences for each task
        """
        P_b, P_s, P_health = self.forward(h)
        
        boarding_conf, boarding_pred = P_b.max(dim=-1)
        stop_conf, stop_pred = P_s.max(dim=-1)
        health_conf, health_pred = P_health.max(dim=-1)
        
        return {
            "boarding": {
                "prediction": boarding_pred,
                "confidence": boarding_conf,
                "probabilities": P_b
            },
            "stop": {
                "prediction": stop_pred,
                "confidence": stop_conf,
                "probabilities": P_s
            },
            "health": {
                "prediction": health_pred,
                "confidence": health_conf,
                "probabilities": P_health
            }
        }


# Label mappings
BOARDING_LABELS = {
    0: "correct_bus",
    1: "wrong_bus",
    2: "uncertain"
}

STOP_LABELS = {
    0: "not_approaching",
    1: "approaching",
    2: "arrived",
    3: "passed"
}

HEALTH_LABELS = {
    0: "normal",
    1: "low_risk",
    2: "medium_risk",
    3: "high_risk",
    4: "critical"
}
