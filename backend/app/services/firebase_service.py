"""
CARES-Transit - Firebase Service
Handles all Firebase Realtime Database operations.
"""
import json
from typing import Optional, Dict, Any, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Flag to track if Firebase is available
_firebase_available = False
_db = None

try:
    import firebase_admin
    from firebase_admin import credentials, db
    _firebase_available = True
except ImportError:
    logger.warning("firebase-admin not installed. Using mock database.")


class FirebaseService:
    """
    Service for Firebase Realtime Database operations.
    Falls back to in-memory storage if Firebase is not configured.
    """
    
    def __init__(self, credentials_path: Optional[str] = None, database_url: Optional[str] = None):
        self.initialized = False
        self._mock_db: Dict[str, Any] = {
            "users": {},
            "sensor_data": {},
            "alerts": {},
            "routes": {},
            "health_history": {}
        }
        
        if _firebase_available and credentials_path and database_url:
            try:
                cred = credentials.Certificate(credentials_path)
                firebase_admin.initialize_app(cred, {
                    'databaseURL': database_url
                })
                self.initialized = True
                logger.info("Firebase initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Firebase: {e}")
                logger.info("Using mock database instead")
        else:
            logger.info("Firebase not configured. Using mock database.")
    
    def _get_ref(self, path: str):
        """Get a database reference for the given path."""
        if self.initialized:
            return db.reference(path)
        return None
    
    # ==================== User Operations ====================
    
    async def create_user(self, user_id: str, user_data: Dict[str, Any]) -> bool:
        """Create a new user profile."""
        try:
            user_data["created_at"] = datetime.utcnow().isoformat()
            user_data["updated_at"] = datetime.utcnow().isoformat()
            
            if self.initialized:
                ref = self._get_ref(f"users/{user_id}")
                ref.set(user_data)
            else:
                self._mock_db["users"][user_id] = user_data
            
            logger.info(f"Created user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to create user {user_id}: {e}")
            return False
    
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a user profile by ID."""
        try:
            if self.initialized:
                ref = self._get_ref(f"users/{user_id}")
                return ref.get()
            else:
                return self._mock_db["users"].get(user_id)
        except Exception as e:
            logger.error(f"Failed to get user {user_id}: {e}")
            return None
    
    async def update_user(self, user_id: str, updates: Dict[str, Any]) -> bool:
        """Update user profile fields."""
        try:
            updates["updated_at"] = datetime.utcnow().isoformat()
            
            if self.initialized:
                ref = self._get_ref(f"users/{user_id}")
                ref.update(updates)
            else:
                if user_id in self._mock_db["users"]:
                    self._mock_db["users"][user_id].update(updates)
            
            logger.info(f"Updated user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update user {user_id}: {e}")
            return False
    
    async def get_all_users(self) -> List[Dict[str, Any]]:
        """Retrieve all user profiles."""
        try:
            if self.initialized:
                ref = self._get_ref("users")
                data = ref.get()
                return list(data.values()) if data else []
            else:
                return list(self._mock_db["users"].values())
        except Exception as e:
            logger.error(f"Failed to get all users: {e}")
            return []
    
    # ==================== Sensor Data Operations ====================
    
    async def store_sensor_data(self, device_id: str, data: Dict[str, Any]) -> str:
        """Store a sensor data reading."""
        try:
            data["timestamp"] = datetime.utcnow().isoformat()
            
            if self.initialized:
                ref = self._get_ref(f"sensor_data/{device_id}")
                new_ref = ref.push(data)
                return new_ref.key
            else:
                if device_id not in self._mock_db["sensor_data"]:
                    self._mock_db["sensor_data"][device_id] = []
                
                data_id = f"data_{len(self._mock_db['sensor_data'][device_id])}"
                data["id"] = data_id
                self._mock_db["sensor_data"][device_id].append(data)
                return data_id
        except Exception as e:
            logger.error(f"Failed to store sensor data: {e}")
            return ""
    
    async def get_recent_sensor_data(self, device_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent sensor data for a device."""
        try:
            if self.initialized:
                ref = self._get_ref(f"sensor_data/{device_id}")
                data = ref.order_by_child("timestamp").limit_to_last(limit).get()
                return list(data.values()) if data else []
            else:
                device_data = self._mock_db["sensor_data"].get(device_id, [])
                return device_data[-limit:]
        except Exception as e:
            logger.error(f"Failed to get sensor data for {device_id}: {e}")
            return []
    
    # ==================== Alert Operations ====================
    
    async def create_alert(self, alert_id: str, alert_data: Dict[str, Any]) -> bool:
        """Create a new alert."""
        try:
            alert_data["created_at"] = datetime.utcnow().isoformat()
            
            if self.initialized:
                ref = self._get_ref(f"alerts/{alert_id}")
                ref.set(alert_data)
            else:
                self._mock_db["alerts"][alert_id] = alert_data
            
            logger.info(f"Created alert: {alert_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to create alert {alert_id}: {e}")
            return False
    
    async def get_user_alerts(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get alerts for a specific user."""
        try:
            if self.initialized:
                ref = self._get_ref("alerts")
                data = ref.order_by_child("user_id").equal_to(user_id).limit_to_last(limit).get()
                return list(data.values()) if data else []
            else:
                return [
                    a for a in self._mock_db["alerts"].values() 
                    if a.get("user_id") == user_id
                ][-limit:]
        except Exception as e:
            logger.error(f"Failed to get alerts for user {user_id}: {e}")
            return []
    
    # ==================== Health History Operations ====================
    
    async def store_health_reading(self, user_id: str, health_data: Dict[str, Any]) -> bool:
        """Store a health reading for trend analysis."""
        try:
            health_data["timestamp"] = datetime.utcnow().isoformat()
            
            if self.initialized:
                ref = self._get_ref(f"health_history/{user_id}")
                ref.push(health_data)
            else:
                if user_id not in self._mock_db["health_history"]:
                    self._mock_db["health_history"][user_id] = []
                self._mock_db["health_history"][user_id].append(health_data)
            
            return True
        except Exception as e:
            logger.error(f"Failed to store health reading: {e}")
            return False
    
    async def get_health_history(self, user_id: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get health history for LSTM trend analysis."""
        try:
            if self.initialized:
                ref = self._get_ref(f"health_history/{user_id}")
                data = ref.order_by_child("timestamp").limit_to_last(limit).get()
                return list(data.values()) if data else []
            else:
                return self._mock_db["health_history"].get(user_id, [])[-limit:]
        except Exception as e:
            logger.error(f"Failed to get health history for {user_id}: {e}")
            return []
    
    # ==================== Route Operations ====================
    
    async def update_route_preference(self, user_id: str, route_id: str, travel_count: int) -> bool:
        """Update route preference data for Bayesian learning."""
        try:
            data = {
                "route_id": route_id,
                "travel_count": travel_count,
                "updated_at": datetime.utcnow().isoformat()
            }
            
            if self.initialized:
                ref = self._get_ref(f"routes/{user_id}/{route_id}")
                ref.set(data)
            else:
                if user_id not in self._mock_db["routes"]:
                    self._mock_db["routes"][user_id] = {}
                self._mock_db["routes"][user_id][route_id] = data
            
            return True
        except Exception as e:
            logger.error(f"Failed to update route preference: {e}")
            return False
    
    async def get_user_routes(self, user_id: str) -> Dict[str, Any]:
        """Get all route preferences for a user."""
        try:
            if self.initialized:
                ref = self._get_ref(f"routes/{user_id}")
                return ref.get() or {}
            else:
                return self._mock_db["routes"].get(user_id, {})
        except Exception as e:
            logger.error(f"Failed to get routes for user {user_id}: {e}")
            return {}


# Singleton instance
_firebase_service: Optional[FirebaseService] = None


def get_firebase_service() -> FirebaseService:
    """Get or create the Firebase service singleton."""
    global _firebase_service
    if _firebase_service is None:
        from .config import settings
        _firebase_service = FirebaseService(
            credentials_path=settings.FIREBASE_CREDENTIALS_PATH,
            database_url=settings.FIREBASE_DATABASE_URL
        )
    return _firebase_service
