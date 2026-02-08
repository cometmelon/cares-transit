"""
CARES-Transit - CAM-HAF Feature Extractors
Per-modality neural network encoders (Eq.10: z_i = ψ_i(X_i))
"""
import torch
import torch.nn as nn
from typing import Dict, Optional


class RFIDExtractor(nn.Module):
    """
    RFID feature extractor.
    Input: Bus ID (embedded), timestamp, signal power
    Output: Latent features z_RFID
    """
    
    def __init__(
        self,
        num_buses: int = 100,
        embed_dim: int = 16,
        hidden_dim: int = 32,
        output_dim: int = 16
    ):
        super().__init__()
        
        self.bus_embedding = nn.Embedding(num_buses, embed_dim)
        
        # Input: bus_embed + timestamp + signal_power
        self.encoder = nn.Sequential(
            nn.Linear(embed_dim + 2, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim),
            nn.ReLU()
        )
    
    def forward(self, bus_id: torch.Tensor, timestamp: torch.Tensor, signal_power: torch.Tensor) -> torch.Tensor:
        """
        Args:
            bus_id: (batch,) Long tensor of bus IDs
            timestamp: (batch,) Float tensor of normalized timestamps
            signal_power: (batch,) Float tensor of signal power
        
        Returns:
            z_RFID: (batch, output_dim)
        """
        bus_embed = self.bus_embedding(bus_id)
        x = torch.cat([bus_embed, timestamp.unsqueeze(-1), signal_power.unsqueeze(-1)], dim=-1)
        return self.encoder(x)


class BLEExtractor(nn.Module):
    """
    BLE beacon feature extractor.
    Input: RSSI, estimated distance, beacon context
    Output: Latent features z_BLE
    """
    
    def __init__(
        self,
        num_beacons: int = 50,
        embed_dim: int = 8,
        hidden_dim: int = 32,
        output_dim: int = 16
    ):
        super().__init__()
        
        self.beacon_embedding = nn.Embedding(num_beacons, embed_dim)
        
        # Input: beacon_embed + rssi + distance + route_signal
        self.encoder = nn.Sequential(
            nn.Linear(embed_dim + 3, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim),
            nn.ReLU()
        )
    
    def forward(
        self,
        beacon_id: torch.Tensor,
        rssi: torch.Tensor,
        distance: torch.Tensor,
        route_signal: torch.Tensor
    ) -> torch.Tensor:
        """
        Args:
            beacon_id: (batch,) Long tensor of beacon IDs
            rssi: (batch,) Float tensor of RSSI values
            distance: (batch,) Float tensor of estimated distances
            route_signal: (batch,) Float tensor indicating route advertisement strength
        
        Returns:
            z_BLE: (batch, output_dim)
        """
        beacon_embed = self.beacon_embedding(beacon_id)
        x = torch.cat([
            beacon_embed,
            rssi.unsqueeze(-1),
            distance.unsqueeze(-1),
            route_signal.unsqueeze(-1)
        ], dim=-1)
        return self.encoder(x)


class GPSExtractor(nn.Module):
    """
    GPS telemetry feature extractor.
    Input: Latitude, longitude, speed, heading, accuracy
    Output: Latent features z_GPS
    """
    
    def __init__(
        self,
        hidden_dim: int = 32,
        output_dim: int = 16
    ):
        super().__init__()
        
        # Input: lat, lon, speed, heading, accuracy (5 features)
        self.encoder = nn.Sequential(
            nn.Linear(5, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim),
            nn.ReLU()
        )
    
    def forward(
        self,
        latitude: torch.Tensor,
        longitude: torch.Tensor,
        speed: torch.Tensor,
        heading: torch.Tensor,
        accuracy: torch.Tensor
    ) -> torch.Tensor:
        """
        Args:
            latitude: (batch,) Float tensor (normalized)
            longitude: (batch,) Float tensor (normalized)
            speed: (batch,) Float tensor in m/s
            heading: (batch,) Float tensor in radians
            accuracy: (batch,) Float tensor in meters
        
        Returns:
            z_GPS: (batch, output_dim)
        """
        x = torch.stack([latitude, longitude, speed, heading, accuracy], dim=-1)
        return self.encoder(x)


class IMUExtractor(nn.Module):
    """
    IMU feature extractor (Eq.3: M(t) = {a_x, a_y, a_z, g_x, g_y, g_z}).
    Processes a sequence of IMU readings to capture gait patterns.
    """
    
    def __init__(
        self,
        input_dim: int = 6,  # 3 accel + 3 gyro
        hidden_dim: int = 64,
        output_dim: int = 16,
        seq_length: int = 50  # 50 readings at 50Hz = 1 second
    ):
        super().__init__()
        
        self.seq_length = seq_length
        
        # 1D CNN for temporal patterns
        self.conv = nn.Sequential(
            nn.Conv1d(input_dim, 32, kernel_size=5, padding=2),
            nn.ReLU(),
            nn.MaxPool1d(2),
            nn.Conv1d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool1d(1)
        )
        
        self.fc = nn.Sequential(
            nn.Linear(64, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim),
            nn.ReLU()
        )
    
    def forward(self, imu_sequence: torch.Tensor) -> torch.Tensor:
        """
        Args:
            imu_sequence: (batch, seq_length, 6) Float tensor
                          Columns: [accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z]
        
        Returns:
            z_IMU: (batch, output_dim)
        """
        # Reshape for Conv1d: (batch, channels, seq_length)
        x = imu_sequence.permute(0, 2, 1)
        x = self.conv(x)
        x = x.squeeze(-1)  # (batch, 64)
        return self.fc(x)


class HealthExtractor(nn.Module):
    """
    Health/physiological feature extractor.
    Processes heart rate and SpO2 with temporal context.
    """
    
    def __init__(
        self,
        hidden_dim: int = 32,
        output_dim: int = 16,
        seq_length: int = 10  # 10 readings at 1Hz = 10 seconds
    ):
        super().__init__()
        
        self.seq_length = seq_length
        
        # LSTM for temporal health patterns
        self.lstm = nn.LSTM(
            input_size=2,  # HR + SpO2
            hidden_size=hidden_dim,
            num_layers=1,
            batch_first=True
        )
        
        self.fc = nn.Sequential(
            nn.Linear(hidden_dim, output_dim),
            nn.ReLU()
        )
    
    def forward(self, health_sequence: torch.Tensor) -> torch.Tensor:
        """
        Args:
            health_sequence: (batch, seq_length, 2) Float tensor
                            Columns: [heart_rate, spo2]
        
        Returns:
            z_Health: (batch, output_dim)
        """
        _, (h_n, _) = self.lstm(health_sequence)
        x = h_n.squeeze(0)  # (batch, hidden_dim)
        return self.fc(x)


class MultiModalFeatureExtractor(nn.Module):
    """
    Combined feature extractor for all modalities.
    Outputs concatenated feature vector Z (Eq.11).
    """
    
    def __init__(
        self,
        num_buses: int = 100,
        num_beacons: int = 50,
        feature_dim: int = 16
    ):
        super().__init__()
        
        self.rfid_extractor = RFIDExtractor(num_buses=num_buses, output_dim=feature_dim)
        self.ble_extractor = BLEExtractor(num_beacons=num_beacons, output_dim=feature_dim)
        self.gps_extractor = GPSExtractor(output_dim=feature_dim)
        self.imu_extractor = IMUExtractor(output_dim=feature_dim)
        self.health_extractor = HealthExtractor(output_dim=feature_dim)
        
        self.output_dim = feature_dim * 5  # 5 modalities
    
    def forward(
        self,
        rfid_data: Optional[Dict[str, torch.Tensor]] = None,
        ble_data: Optional[Dict[str, torch.Tensor]] = None,
        gps_data: Optional[Dict[str, torch.Tensor]] = None,
        imu_data: Optional[torch.Tensor] = None,
        health_data: Optional[torch.Tensor] = None,
        batch_size: int = 1
    ) -> torch.Tensor:
        """
        Extract and concatenate features from all modalities.
        
        Returns:
            Z: (batch, output_dim) Concatenated feature vector (Eq.11)
        """
        device = next(self.parameters()).device
        features = []
        
        # RFID features
        if rfid_data is not None:
            z_rfid = self.rfid_extractor(**rfid_data)
        else:
            z_rfid = torch.zeros(batch_size, 16, device=device)
        features.append(z_rfid)
        
        # BLE features
        if ble_data is not None:
            z_ble = self.ble_extractor(**ble_data)
        else:
            z_ble = torch.zeros(batch_size, 16, device=device)
        features.append(z_ble)
        
        # GPS features
        if gps_data is not None:
            z_gps = self.gps_extractor(**gps_data)
        else:
            z_gps = torch.zeros(batch_size, 16, device=device)
        features.append(z_gps)
        
        # IMU features
        if imu_data is not None:
            z_imu = self.imu_extractor(imu_data)
        else:
            z_imu = torch.zeros(batch_size, 16, device=device)
        features.append(z_imu)
        
        # Health features
        if health_data is not None:
            z_health = self.health_extractor(health_data)
        else:
            z_health = torch.zeros(batch_size, 16, device=device)
        features.append(z_health)
        
        # Concatenate: Z = [z_RFID, z_BLE, z_GPS, z_IMU, z_Health]
        Z = torch.cat(features, dim=-1)
        
        return Z
