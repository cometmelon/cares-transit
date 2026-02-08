"""
CARES-Transit - Dataset and Data Loading
"""
import torch
from torch.utils.data import Dataset, DataLoader
from typing import Dict, List, Optional, Tuple
import json
import numpy as np
from pathlib import Path


class CARESTDataset(Dataset):
    """
    PyTorch Dataset for CARES-Transit multi-modal sensor data.
    
    Expected data format (JSON):
    {
        "sessions": [
            {
                "session_id": "...",
                "user_id": "...",
                "rfid": [...],
                "ble": [...],
                "gps": [...],
                "imu": [...],
                "health": [...],
                "labels": {
                    "boarding": 0/1/2,
                    "stop": 0/1/2/3,
                    "health": 0/1/2/3/4
                }
            }
        ]
    }
    """
    
    def __init__(
        self,
        data_path: str,
        seq_length_imu: int = 50,
        seq_length_health: int = 10,
        transform=None
    ):
        self.data_path = Path(data_path)
        self.seq_length_imu = seq_length_imu
        self.seq_length_health = seq_length_health
        self.transform = transform
        
        self.samples = []
        self._load_data()
    
    def _load_data(self):
        """Load and preprocess data from file."""
        if self.data_path.suffix == '.json':
            with open(self.data_path) as f:
                data = json.load(f)
            self.samples = data.get("sessions", [])
        elif self.data_path.suffix == '.jsonl':
            with open(self.data_path) as f:
                self.samples = [json.loads(line) for line in f]
    
    def __len__(self) -> int:
        return len(self.samples)
    
    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        sample = self.samples[idx]
        
        # Process each modality
        rfid = self._process_rfid(sample.get("rfid", {}))
        ble = self._process_ble(sample.get("ble", {}))
        gps = self._process_gps(sample.get("gps", {}))
        imu = self._process_imu(sample.get("imu", []))
        health = self._process_health(sample.get("health", []))
        
        # Labels
        labels = sample.get("labels", {})
        
        return {
            "rfid": rfid,
            "ble": ble,
            "gps": gps,
            "imu": imu,
            "health": health,
            "boarding_label": torch.tensor(labels.get("boarding", 0)),
            "stop_label": torch.tensor(labels.get("stop", 0)),
            "health_label": torch.tensor(labels.get("health", 0)),
            "user_id": sample.get("user_id", "unknown")
        }
    
    def _process_rfid(self, data: Dict) -> Dict[str, torch.Tensor]:
        return {
            "bus_id": torch.tensor(data.get("bus_id", 0), dtype=torch.long),
            "timestamp": torch.tensor(data.get("timestamp", 0.0), dtype=torch.float),
            "signal_power": torch.tensor(data.get("signal_power", 0.0), dtype=torch.float)
        }
    
    def _process_ble(self, data: Dict) -> Dict[str, torch.Tensor]:
        return {
            "beacon_id": torch.tensor(data.get("beacon_id", 0), dtype=torch.long),
            "rssi": torch.tensor(data.get("rssi", -60.0), dtype=torch.float),
            "distance": torch.tensor(data.get("distance", 1.0), dtype=torch.float),
            "route_signal": torch.tensor(data.get("route_signal", 0.0), dtype=torch.float)
        }
    
    def _process_gps(self, data: Dict) -> Dict[str, torch.Tensor]:
        return {
            "latitude": torch.tensor(data.get("latitude", 0.0), dtype=torch.float),
            "longitude": torch.tensor(data.get("longitude", 0.0), dtype=torch.float),
            "speed": torch.tensor(data.get("speed", 0.0), dtype=torch.float),
            "heading": torch.tensor(data.get("heading", 0.0), dtype=torch.float),
            "accuracy": torch.tensor(data.get("accuracy", 10.0), dtype=torch.float)
        }
    
    def _process_imu(self, data: List) -> torch.Tensor:
        if not data:
            return torch.zeros(self.seq_length_imu, 6)
        
        arr = np.array(data)
        if len(arr) < self.seq_length_imu:
            padding = np.zeros((self.seq_length_imu - len(arr), 6))
            arr = np.vstack([arr, padding])
        else:
            arr = arr[-self.seq_length_imu:]
        
        return torch.tensor(arr, dtype=torch.float)
    
    def _process_health(self, data: List) -> torch.Tensor:
        if not data:
            return torch.zeros(self.seq_length_health, 2)
        
        arr = np.array([[d.get("hr", 75), d.get("spo2", 98)] for d in data])
        if len(arr) < self.seq_length_health:
            padding = np.full((self.seq_length_health - len(arr), 2), [75, 98])
            arr = np.vstack([arr, padding])
        else:
            arr = arr[-self.seq_length_health:]
        
        return torch.tensor(arr, dtype=torch.float)


def create_dataloaders(
    train_path: str,
    val_path: str,
    test_path: str,
    batch_size: int = 32,
    num_workers: int = 4
) -> Tuple[DataLoader, DataLoader, DataLoader]:
    """Create train, validation, and test dataloaders."""
    
    train_ds = CARESTDataset(train_path)
    val_ds = CARESTDataset(val_path)
    test_ds = CARESTDataset(test_path)
    
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=num_workers)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers)
    test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers)
    
    return train_loader, val_loader, test_loader
