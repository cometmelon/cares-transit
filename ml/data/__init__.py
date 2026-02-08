"""CARES-Transit Data Module"""
from .dataset import CARESTDataset, create_dataloaders
from .preprocessing import (
    median_filter, rssi_to_distance, normalize_imu,
    compute_gait_features, generate_synthetic_sample
)

__all__ = [
    "CARESTDataset", "create_dataloaders",
    "median_filter", "rssi_to_distance", "normalize_imu",
    "compute_gait_features", "generate_synthetic_sample"
]
