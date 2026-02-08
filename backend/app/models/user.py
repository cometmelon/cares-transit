"""
CARES-Transit Pydantic Models - User
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class UserProfile(BaseModel):
    """
    User profile model storing personalization parameters.
    Corresponds to Eq.6: U_p = {μ_r, μ_gait, μ_HR, μ_SpO2}
    """
    user_id: str = Field(..., description="Unique user identifier")
    name: str = Field(..., description="User's name")
    
    # Personalization parameters (long-run averages)
    mu_route: Optional[float] = Field(default=0.0, description="Route preference average")
    mu_gait: Optional[float] = Field(default=0.0, description="Gait pattern average")
    mu_hr: Optional[float] = Field(default=75.0, description="Heart rate baseline")
    mu_spo2: Optional[float] = Field(default=98.0, description="SpO2 baseline")
    
    # Preferences
    preferred_routes: List[str] = Field(default_factory=list, description="Preferred route IDs")
    vibration_intensity: str = Field(default="medium", description="Feedback intensity: low/medium/high")
    audio_enabled: bool = Field(default=True, description="Enable audio alerts")
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    device_id: Optional[str] = Field(default=None, description="Associated edge device ID")


class UserCreate(BaseModel):
    """Request model for creating a new user."""
    name: str
    device_id: Optional[str] = None
    vibration_intensity: str = "medium"
    audio_enabled: bool = True


class UserUpdate(BaseModel):
    """Request model for updating user profile."""
    name: Optional[str] = None
    mu_hr: Optional[float] = None
    mu_spo2: Optional[float] = None
    vibration_intensity: Optional[str] = None
    audio_enabled: Optional[bool] = None
    preferred_routes: Optional[List[str]] = None


class UserResponse(BaseModel):
    """Response model for user operations."""
    success: bool
    message: str
    user: Optional[UserProfile] = None
