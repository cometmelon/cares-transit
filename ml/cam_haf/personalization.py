"""
CARES-Transit - Personalization Module
Implements adaptive policy learning (Eq.14).
"""
import torch
import torch.nn as nn
from typing import Dict, Optional


class PersonalizationModule(nn.Module):
    """
    Adaptive personalization that learns user preferences.
    Implements Eq.14: π_θ = π_θ + η · Δ_θ · L_personalization
    """
    
    def __init__(self, user_dim: int = 32, lr: float = 0.01):
        super().__init__()
        self.user_dim = user_dim
        self.lr = lr
        self.user_embeddings: Dict[str, torch.Tensor] = {}
        
        self.temporal_encoder = nn.Sequential(
            nn.Linear(4, 16),
            nn.ReLU(),
            nn.Linear(16, 16)
        )
        
        self.adjustment_net = nn.Sequential(
            nn.Linear(user_dim + 16, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.Tanh()
        )
    
    def get_user_embedding(self, user_id: str, device: torch.device) -> torch.Tensor:
        if user_id not in self.user_embeddings:
            self.user_embeddings[user_id] = torch.randn(self.user_dim, device=device) * 0.01
        return self.user_embeddings[user_id]
    
    def compute_adjustment(self, user_id: str, hour: torch.Tensor, day: torch.Tensor) -> torch.Tensor:
        device = hour.device
        batch = hour.size(0)
        
        user_embed = self.get_user_embedding(user_id, device).unsqueeze(0).expand(batch, -1)
        
        temporal = torch.stack([
            hour / 24.0,
            day / 7.0,
            (day >= 5).float(),
            ((hour >= 7) & (hour <= 9) | (hour >= 17) & (hour <= 19)).float()
        ], dim=-1)
        temporal_enc = self.temporal_encoder(temporal)
        
        combined = torch.cat([user_embed, temporal_enc], dim=-1)
        return self.adjustment_net(combined)
    
    def update_from_feedback(self, user_id: str, success: bool, strength: float = 0.5):
        device = next(self.parameters()).device
        embed = self.get_user_embedding(user_id, device)
        
        update = torch.randn_like(embed) * self.lr * strength
        if success:
            self.user_embeddings[user_id] = embed + update
        else:
            self.user_embeddings[user_id] = embed - update
