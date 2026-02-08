"""
CARES-Transit - CAM-HAF Multimodal Encoder
Implements the encoder E(Z) that maps fused features to latent state (Eq.12).
"""
import torch
import torch.nn as nn
from typing import Optional


class MultiModalEncoder(nn.Module):
    """
    Multimodal encoder that maps the concatenated feature vector Z
    to a compact latent representation h.
    
    Implements Eq.12: h = E(Z)
    
    Architecture options:
    - MLP: Simple feedforward network
    - Transformer: Self-attention based encoder
    """
    
    def __init__(
        self,
        input_dim: int = 80,  # 5 modalities * 16 features each
        hidden_dim: int = 128,
        latent_dim: int = 64,
        num_layers: int = 2,
        dropout: float = 0.1,
        encoder_type: str = "mlp"
    ):
        super().__init__()
        
        self.input_dim = input_dim
        self.latent_dim = latent_dim
        self.encoder_type = encoder_type
        
        if encoder_type == "mlp":
            self._build_mlp_encoder(input_dim, hidden_dim, latent_dim, num_layers, dropout)
        elif encoder_type == "transformer":
            self._build_transformer_encoder(input_dim, hidden_dim, latent_dim, num_layers, dropout)
        else:
            raise ValueError(f"Unknown encoder type: {encoder_type}")
    
    def _build_mlp_encoder(
        self,
        input_dim: int,
        hidden_dim: int,
        latent_dim: int,
        num_layers: int,
        dropout: float
    ):
        """Build MLP-based encoder."""
        layers = []
        
        # Input layer
        layers.append(nn.Linear(input_dim, hidden_dim))
        layers.append(nn.LayerNorm(hidden_dim))
        layers.append(nn.ReLU())
        layers.append(nn.Dropout(dropout))
        
        # Hidden layers
        for _ in range(num_layers - 1):
            layers.append(nn.Linear(hidden_dim, hidden_dim))
            layers.append(nn.LayerNorm(hidden_dim))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout))
        
        # Output layer
        layers.append(nn.Linear(hidden_dim, latent_dim))
        layers.append(nn.LayerNorm(latent_dim))
        
        self.encoder = nn.Sequential(*layers)
    
    def _build_transformer_encoder(
        self,
        input_dim: int,
        hidden_dim: int,
        latent_dim: int,
        num_layers: int,
        dropout: float
    ):
        """Build Transformer-based encoder for modality fusion."""
        # Project input to hidden dim
        self.input_projection = nn.Linear(input_dim, hidden_dim)
        
        # Learnable [CLS] token for aggregation
        self.cls_token = nn.Parameter(torch.randn(1, 1, hidden_dim))
        
        # Positional embedding (for 5 modalities + CLS)
        self.pos_embedding = nn.Parameter(torch.randn(1, 6, hidden_dim))
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=hidden_dim,
            nhead=4,
            dim_feedforward=hidden_dim * 4,
            dropout=dropout,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        # Output projection
        self.output_projection = nn.Linear(hidden_dim, latent_dim)
        self.output_norm = nn.LayerNorm(latent_dim)
        
        # Store for forward
        self._hidden_dim = hidden_dim
    
    def forward(self, Z: torch.Tensor) -> torch.Tensor:
        """
        Encode concatenated feature vector to latent state.
        
        Args:
            Z: (batch, input_dim) Concatenated modality features
        
        Returns:
            h: (batch, latent_dim) Latent state representation
        """
        if self.encoder_type == "mlp":
            return self.encoder(Z)
        else:
            return self._forward_transformer(Z)
    
    def _forward_transformer(self, Z: torch.Tensor) -> torch.Tensor:
        """Forward pass for transformer encoder."""
        batch_size = Z.size(0)
        
        # Project input
        x = self.input_projection(Z)  # (batch, hidden_dim)
        
        # Reshape to (batch, 5, hidden_dim) for 5 modalities
        # Assuming Z is organized as [z_RFID, z_BLE, z_GPS, z_IMU, z_Health]
        # Each with 16 features
        x = x.view(batch_size, 5, -1)  # (batch, 5, hidden_dim // 5)
        
        # Pad to match hidden_dim
        if x.size(-1) != self._hidden_dim:
            padding = torch.zeros(batch_size, 5, self._hidden_dim - x.size(-1), device=x.device)
            x = torch.cat([x, padding], dim=-1)
        
        # Add CLS token
        cls_tokens = self.cls_token.expand(batch_size, -1, -1)
        x = torch.cat([cls_tokens, x], dim=1)  # (batch, 6, hidden_dim)
        
        # Add positional embedding
        x = x + self.pos_embedding
        
        # Apply transformer
        x = self.transformer(x)
        
        # Extract CLS token output
        cls_output = x[:, 0]  # (batch, hidden_dim)
        
        # Project to latent dim
        h = self.output_projection(cls_output)
        h = self.output_norm(h)
        
        return h


class ContextEncoder(nn.Module):
    """
    Context-aware encoder that incorporates user personalization.
    Extends the base encoder with personalization vector U_p.
    """
    
    def __init__(
        self,
        feature_dim: int = 80,
        personalization_dim: int = 4,  # {μ_r, μ_gait, μ_HR, μ_SpO2}
        hidden_dim: int = 128,
        latent_dim: int = 64,
        dropout: float = 0.1
    ):
        super().__init__()
        
        # Process personalization vector
        self.personalization_encoder = nn.Sequential(
            nn.Linear(personalization_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 16)
        )
        
        # Combined encoder
        self.combined_encoder = nn.Sequential(
            nn.Linear(feature_dim + 16, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, latent_dim),
            nn.LayerNorm(latent_dim)
        )
    
    def forward(
        self,
        Z: torch.Tensor,
        U_p: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Encode features with personalization context.
        
        Args:
            Z: (batch, feature_dim) Concatenated modality features
            U_p: (batch, 4) Personalization vector [μ_r, μ_gait, μ_HR, μ_SpO2]
        
        Returns:
            h: (batch, latent_dim) Context-aware latent state
        """
        if U_p is not None:
            p_embed = self.personalization_encoder(U_p)
            combined = torch.cat([Z, p_embed], dim=-1)
        else:
            # Pad with zeros if no personalization
            padding = torch.zeros(Z.size(0), 16, device=Z.device)
            combined = torch.cat([Z, padding], dim=-1)
        
        return self.combined_encoder(combined)
