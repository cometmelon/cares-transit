"""
CARES-Transit - User Profile Service
Manages user profiles and personalization parameters (Eq.6).
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
import logging

from ..models.user import UserProfile, UserCreate, UserUpdate
from .firebase_service import get_firebase_service

logger = logging.getLogger(__name__)


class UserProfileService:
    """
    Service for managing user profiles and personalization.
    
    Handles user profile CRUD and maintains personalization parameters:
    U_p = {μ_r, μ_gait, μ_HR, μ_SpO2} (Eq.6)
    """
    
    def __init__(self):
        self.firebase = get_firebase_service()
    
    async def create_user(self, user_data: UserCreate) -> Optional[UserProfile]:
        """
        Create a new user profile with default personalization parameters.
        
        Args:
            user_data: User creation request data
        
        Returns:
            Created UserProfile or None if failed
        """
        import uuid
        user_id = str(uuid.uuid4())
        
        profile = UserProfile(
            user_id=user_id,
            name=user_data.name,
            device_id=user_data.device_id,
            vibration_intensity=user_data.vibration_intensity,
            audio_enabled=user_data.audio_enabled,
            # Default personalization parameters
            mu_route=0.0,
            mu_gait=0.0,
            mu_hr=75.0,   # Default HR baseline
            mu_spo2=98.0  # Default SpO2 baseline
        )
        
        success = await self.firebase.create_user(
            user_id=user_id,
            user_data=profile.model_dump(mode='json')
        )
        
        if success:
            logger.info(f"Created user profile: {user_id}")
            return profile
        return None
    
    async def get_user(self, user_id: str) -> Optional[UserProfile]:
        """Get a user profile by ID."""
        data = await self.firebase.get_user(user_id)
        if data:
            return UserProfile(**data)
        return None
    
    async def update_user(self, user_id: str, updates: UserUpdate) -> Optional[UserProfile]:
        """
        Update user profile fields.
        
        Args:
            user_id: User identifier
            updates: Fields to update
        
        Returns:
            Updated UserProfile or None if failed
        """
        update_dict = updates.model_dump(exclude_unset=True)
        
        if not update_dict:
            return await self.get_user(user_id)
        
        success = await self.firebase.update_user(user_id, update_dict)
        
        if success:
            return await self.get_user(user_id)
        return None
    
    async def get_all_users(self) -> List[UserProfile]:
        """Get all user profiles."""
        data = await self.firebase.get_all_users()
        return [UserProfile(**u) for u in data]
    
    async def update_health_baseline(
        self,
        user_id: str,
        heart_rate: float,
        spo2: float,
        alpha: float = 0.1  # Learning rate for EMA
    ) -> bool:
        """
        Update health baseline using exponential moving average.
        
        Args:
            user_id: User identifier
            heart_rate: New heart rate reading
            spo2: New SpO2 reading
            alpha: Learning rate (0-1), higher = more weight to new values
        
        Returns:
            True if update successful
        """
        user = await self.get_user(user_id)
        if not user:
            return False
        
        # Exponential moving average update
        new_mu_hr = (1 - alpha) * user.mu_hr + alpha * heart_rate
        new_mu_spo2 = (1 - alpha) * user.mu_spo2 + alpha * spo2
        
        success = await self.firebase.update_user(user_id, {
            "mu_hr": new_mu_hr,
            "mu_spo2": new_mu_spo2
        })
        
        if success:
            logger.info(f"Updated health baseline for {user_id}: HR={new_mu_hr:.1f}, SpO2={new_mu_spo2:.1f}")
        
        return success
    
    async def update_gait_baseline(
        self,
        user_id: str,
        gait_metric: float,
        alpha: float = 0.05
    ) -> bool:
        """
        Update gait pattern baseline from IMU data.
        
        Args:
            user_id: User identifier
            gait_metric: Computed gait metric from IMU
            alpha: Learning rate
        
        Returns:
            True if update successful
        """
        user = await self.get_user(user_id)
        if not user:
            return False
        
        new_mu_gait = (1 - alpha) * user.mu_gait + alpha * gait_metric
        
        return await self.firebase.update_user(user_id, {
            "mu_gait": new_mu_gait
        })
    
    async def add_preferred_route(self, user_id: str, route_id: str) -> bool:
        """Add a route to user's preferred routes."""
        user = await self.get_user(user_id)
        if not user:
            return False
        
        if route_id not in user.preferred_routes:
            preferred = user.preferred_routes + [route_id]
            return await self.firebase.update_user(user_id, {
                "preferred_routes": preferred
            })
        return True
    
    async def get_personalization_vector(self, user_id: str) -> Optional[Dict[str, float]]:
        """
        Get the personalization vector U_p for CAM-HAF.
        
        Returns:
            Dict with {mu_route, mu_gait, mu_hr, mu_spo2}
        """
        user = await self.get_user(user_id)
        if not user:
            return None
        
        return {
            "mu_route": user.mu_route,
            "mu_gait": user.mu_gait,
            "mu_hr": user.mu_hr,
            "mu_spo2": user.mu_spo2
        }


# Singleton instance
_user_service: Optional[UserProfileService] = None


def get_user_service() -> UserProfileService:
    """Get or create the user profile service singleton."""
    global _user_service
    if _user_service is None:
        _user_service = UserProfileService()
    return _user_service
