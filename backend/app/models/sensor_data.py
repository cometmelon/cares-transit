"""
CARES-Transit Pydantic Models - Sensor Data
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class RFIDData(BaseModel):
    """
    RFID sensor data (Eq.1: S_RFID = f_r(T_bus, τ, P_r))
    """
    bus_id: str = Field(..., description="Bus identifier T_bus")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Timestamp τ")
    signal_power: float = Field(..., description="Received signal power P_r")
    stop_node_id: Optional[str] = Field(default=None, description="Stop node that detected the bus")


class BLEData(BaseModel):
    """
    BLE beacon data (Eq.2: d_BLE = 10^((RSSI_1 - RSSI) / 10n))
    """
    beacon_id: str = Field(..., description="BLE beacon identifier")
    rssi: float = Field(..., description="Received signal strength indicator")
    rssi_reference: float = Field(default=-59.0, description="RSSI at 1 meter (RSSI_1)")
    path_loss_exponent: float = Field(default=2.0, description="Path loss exponent (n)")
    estimated_distance: Optional[float] = Field(default=None, description="Calculated distance in meters")
    route_id: Optional[str] = Field(default=None, description="Advertised route ID")


class GPSData(BaseModel):
    """
    GPS telemetry data for bus localization.
    """
    latitude: float = Field(..., description="GPS latitude")
    longitude: float = Field(..., description="GPS longitude")
    altitude: Optional[float] = Field(default=None, description="Altitude in meters")
    speed: Optional[float] = Field(default=None, description="Speed in m/s")
    heading: Optional[float] = Field(default=None, description="Heading in degrees")
    accuracy: Optional[float] = Field(default=None, description="GPS accuracy in meters")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class IMUData(BaseModel):
    """
    IMU sensor data (Eq.3: M(t) = {a_x, a_y, a_z, g_x, g_y, g_z})
    Tri-axial acceleration and angular velocity.
    """
    # Acceleration (m/s²)
    accel_x: float = Field(..., description="X-axis acceleration")
    accel_y: float = Field(..., description="Y-axis acceleration")
    accel_z: float = Field(..., description="Z-axis acceleration")
    
    # Angular velocity (rad/s)
    gyro_x: float = Field(..., description="X-axis angular velocity")
    gyro_y: float = Field(..., description="Y-axis angular velocity")
    gyro_z: float = Field(..., description="Z-axis angular velocity")
    
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthData(BaseModel):
    """
    Physiological sensor data (Eq.4 & Eq.5).
    Heart rate and SpO2 measurements.
    """
    heart_rate: float = Field(..., description="Heart rate in BPM")
    spo2: float = Field(..., description="Blood oxygen saturation percentage")
    heart_rate_filtered: Optional[float] = Field(default=None, description="Median-filtered HR")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class MultiModalSensorData(BaseModel):
    """
    Combined multi-modal sensor input (Eq.9: X(t) = [I_RFID, P_BLE, G_bus, M(t), H(t)])
    """
    device_id: str = Field(..., description="Edge device identifier")
    user_id: str = Field(..., description="Associated user ID")
    
    rfid: Optional[RFIDData] = None
    ble: Optional[BLEData] = None
    gps: Optional[GPSData] = None
    imu: Optional[IMUData] = None
    health: Optional[HealthData] = None
    
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    
class SensorDataBatch(BaseModel):
    """Batch of sensor readings for bulk processing."""
    device_id: str
    user_id: str
    readings: List[MultiModalSensorData]
