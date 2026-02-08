"""
CARES-Transit - Complete CAM-HAF Model
Context-Aware Multi-Modal Health & Assistive Fusion
"""
import torch
import torch.nn as nn
from typing import Dict, Optional, Tuple

from .feature_extractors import MultiModalFeatureExtractor
from .encoder import MultiModalEncoder, ContextEncoder
from .classifiers import MultiTaskClassifier, BOARDING_LABELS, STOP_LABELS, HEALTH_LABELS
from .health_risk import HealthRiskScorer


class CAMHAFModel(nn.Module):
    """
    Complete CAM-HAF model combining all components.
    
    Pipeline:
    1. Extract features from each modality (Eq.10)
    2. Concatenate into context vector Z (Eq.11)
    3. Encode to latent state h (Eq.12)
    4. Classify boarding, stop, health (Eq.13)
    5. Apply personalization adjustments (Eq.14)
    """
    
    def __init__(
        self,
        num_buses: int = 100,
        num_beacons: int = 50,
        feature_dim: int = 16,
        latent_dim: int = 64,
        use_personalization: bool = True
    ):
        super().__init__()
        
        self.feature_extractor = MultiModalFeatureExtractor(
            num_buses=num_buses,
            num_beacons=num_beacons,
            feature_dim=feature_dim
        )
        
        self.encoder = MultiModalEncoder(
            input_dim=feature_dim * 5,
            latent_dim=latent_dim
        )
        
        self.classifier = MultiTaskClassifier(latent_dim=latent_dim)
        self.health_scorer = HealthRiskScorer()
        self.use_personalization = use_personalization
    
    def forward(
        self,
        rfid_data: Optional[Dict] = None,
        ble_data: Optional[Dict] = None,
        gps_data: Optional[Dict] = None,
        imu_data: Optional[torch.Tensor] = None,
        health_data: Optional[torch.Tensor] = None,
        batch_size: int = 1
    ) -> Dict[str, torch.Tensor]:
        """Full forward pass through CAM-HAF."""
        
        # Step 1-2: Extract and concatenate features
        Z = self.feature_extractor(
            rfid_data=rfid_data,
            ble_data=ble_data,
            gps_data=gps_data,
            imu_data=imu_data,
            health_data=health_data,
            batch_size=batch_size
        )
        
        # Step 3: Encode to latent state
        h = self.encoder(Z)
        
        # Step 4: Multi-task classification
        P_b, P_s, P_health = self.classifier(h)
        
        return {
            "latent": h,
            "boarding_probs": P_b,
            "stop_probs": P_s,
            "health_probs": P_health,
            "context_vector": Z
        }
    
    def predict(self, **kwargs) -> Dict:
        """Get predictions with labels."""
        output = self.forward(**kwargs)
        
        boarding_pred = output["boarding_probs"].argmax(dim=-1)
        stop_pred = output["stop_probs"].argmax(dim=-1)
        health_pred = output["health_probs"].argmax(dim=-1)
        
        return {
            "boarding": {
                "prediction": boarding_pred.item(),
                "label": BOARDING_LABELS[boarding_pred.item()],
                "confidence": output["boarding_probs"].max().item()
            },
            "stop": {
                "prediction": stop_pred.item(),
                "label": STOP_LABELS[stop_pred.item()],
                "confidence": output["stop_probs"].max().item()
            },
            "health": {
                "prediction": health_pred.item(),
                "label": HEALTH_LABELS[health_pred.item()],
                "confidence": output["health_probs"].max().item()
            }
        }


def load_model(path: str, device: str = "cpu") -> CAMHAFModel:
    """Load a trained CAM-HAF model."""
    model = CAMHAFModel()
    model.load_state_dict(torch.load(path, map_location=device))
    model.eval()
    return model
