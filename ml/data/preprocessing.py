"""
CARES-Transit - Data Preprocessing Utilities
"""
import numpy as np
from typing import List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class PreprocessingConfig:
    """Configuration for preprocessing."""
    hr_window: int = 5  # Median filter window for HR
    imu_sample_rate: int = 50  # Hz
    ble_rssi_reference: float = -59.0  # RSSI at 1m
    ble_path_loss: float = 2.0  # Path loss exponent


def median_filter(values: List[float], window: int = 5) -> List[float]:
    """
    Apply median filter to heart rate values (Eq.4).
    HR_f(t) = median(HR(t-k),...,HR(t+k))
    """
    if len(values) < window:
        return values
    
    filtered = []
    half = window // 2
    
    for i in range(len(values)):
        start = max(0, i - half)
        end = min(len(values), i + half + 1)
        filtered.append(float(np.median(values[start:end])))
    
    return filtered


def rssi_to_distance(rssi: float, rssi_ref: float = -59.0, n: float = 2.0) -> float:
    """
    Convert BLE RSSI to distance (Eq.2).
    d_BLE = 10^((RSSI_1 - RSSI) / 10n)
    """
    return 10 ** ((rssi_ref - rssi) / (10 * n))


def normalize_imu(imu_data: np.ndarray) -> np.ndarray:
    """Normalize IMU data to zero mean and unit variance."""
    mean = imu_data.mean(axis=0)
    std = imu_data.std(axis=0) + 1e-8
    return (imu_data - mean) / std


def compute_gait_features(imu_sequence: np.ndarray) -> dict:
    """
    Compute gait features from IMU sequence.
    
    Returns:
        Dict with step_frequency, stability_score, etc.
    """
    if len(imu_sequence) < 10:
        return {"step_frequency": 0.0, "stability": 0.5}
    
    # Acceleration magnitude
    accel = imu_sequence[:, :3]
    mag = np.linalg.norm(accel, axis=1)
    
    # Step detection via peak counting
    peaks = 0
    for i in range(1, len(mag) - 1):
        if mag[i] > mag[i-1] and mag[i] > mag[i+1] and mag[i] > 1.2:
            peaks += 1
    
    duration_sec = len(imu_sequence) / 50  # 50 Hz
    step_freq = peaks / duration_sec if duration_sec > 0 else 0
    
    # Stability from variance
    stability = 1.0 / (1.0 + np.std(mag))
    
    return {
        "step_frequency": step_freq,
        "stability": stability,
        "avg_magnitude": float(np.mean(mag))
    }


def normalize_gps(lat: float, lon: float, center: Tuple[float, float] = None) -> Tuple[float, float]:
    """Normalize GPS coordinates around a center point."""
    if center is None:
        return lat, lon
    
    lat_norm = (lat - center[0]) * 111000  # Approx meters per degree
    lon_norm = (lon - center[1]) * 111000 * np.cos(np.radians(center[0]))
    
    return lat_norm / 10000, lon_norm / 10000  # Scale to reasonable range


def generate_synthetic_sample() -> dict:
    """Generate a synthetic data sample for testing."""
    return {
        "session_id": f"syn_{np.random.randint(10000)}",
        "user_id": f"user_{np.random.randint(100)}",
        "rfid": {
            "bus_id": np.random.randint(100),
            "timestamp": np.random.random(),
            "signal_power": -40 + np.random.random() * 20
        },
        "ble": {
            "beacon_id": np.random.randint(50),
            "rssi": -70 + np.random.random() * 30,
            "distance": 1 + np.random.random() * 10,
            "route_signal": np.random.random()
        },
        "gps": {
            "latitude": 12.9 + np.random.random() * 0.1,
            "longitude": 77.5 + np.random.random() * 0.1,
            "speed": np.random.random() * 15,
            "heading": np.random.random() * 360,
            "accuracy": 5 + np.random.random() * 10
        },
        "imu": np.random.randn(50, 6).tolist(),
        "health": [{"hr": 70 + np.random.random() * 20, "spo2": 95 + np.random.random() * 5} for _ in range(10)],
        "labels": {
            "boarding": np.random.randint(3),
            "stop": np.random.randint(4),
            "health": np.random.randint(5)
        }
    }
