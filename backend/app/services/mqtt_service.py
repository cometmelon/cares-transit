"""
CARES-Transit - MQTT Service
Handles bidirectional communication with edge devices.
"""
import json
import asyncio
from typing import Optional, Callable, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Flag to track if paho-mqtt is available
_mqtt_available = False

try:
    import paho.mqtt.client as mqtt
    _mqtt_available = True
except ImportError:
    logger.warning("paho-mqtt not installed. MQTT functionality disabled.")


class MQTTService:
    """
    MQTT Service for real-time communication with edge devices.
    
    Topics:
    - cares/sensor/{device_id}: Receive sensor data from edge
    - cares/alert/{device_id}: Send alerts to edge device
    - cares/health/{device_id}: Health-related messages
    - cares/config/{device_id}: Configuration updates
    """
    
    def __init__(
        self,
        broker_host: str = "localhost",
        broker_port: int = 1883,
        username: Optional[str] = None,
        password: Optional[str] = None
    ):
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.username = username
        self.password = password
        
        self.client: Optional[mqtt.Client] = None
        self.connected = False
        
        # Callbacks for incoming messages
        self._sensor_callbacks: Dict[str, Callable] = {}
        self._health_callbacks: Dict[str, Callable] = {}
        self._message_queue: asyncio.Queue = asyncio.Queue()
        
        if _mqtt_available:
            self._setup_client()
        else:
            logger.warning("MQTT client not available. Running in mock mode.")
    
    def _setup_client(self):
        """Initialize the MQTT client."""
        self.client = mqtt.Client(
            client_id="cares-transit-backend",
            protocol=mqtt.MQTTv5
        )
        
        # Set callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        
        # Set authentication if provided
        if self.username and self.password:
            self.client.username_pw_set(self.username, self.password)
    
    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        """Callback when connected to broker."""
        if reason_code == 0:
            self.connected = True
            logger.info(f"Connected to MQTT broker at {self.broker_host}:{self.broker_port}")
            
            # Subscribe to sensor data from all devices
            client.subscribe("cares/sensor/+")
            client.subscribe("cares/health/+")
            logger.info("Subscribed to sensor and health topics")
        else:
            logger.error(f"Failed to connect to MQTT broker: {reason_code}")
    
    def _on_disconnect(self, client, userdata, reason_code, properties=None):
        """Callback when disconnected from broker."""
        self.connected = False
        logger.warning(f"Disconnected from MQTT broker: {reason_code}")
    
    def _on_message(self, client, userdata, msg):
        """Callback when a message is received."""
        try:
            topic = msg.topic
            payload = json.loads(msg.payload.decode())
            
            # Extract device_id from topic
            parts = topic.split("/")
            if len(parts) >= 3:
                device_id = parts[2]
                
                # Route to appropriate handler
                if "sensor" in topic:
                    if device_id in self._sensor_callbacks:
                        self._sensor_callbacks[device_id](payload)
                    # Also add to queue for async processing
                    asyncio.create_task(
                        self._message_queue.put({
                            "type": "sensor",
                            "device_id": device_id,
                            "data": payload,
                            "timestamp": datetime.utcnow().isoformat()
                        })
                    )
                    
                elif "health" in topic:
                    if device_id in self._health_callbacks:
                        self._health_callbacks[device_id](payload)
                    asyncio.create_task(
                        self._message_queue.put({
                            "type": "health",
                            "device_id": device_id,
                            "data": payload,
                            "timestamp": datetime.utcnow().isoformat()
                        })
                    )
                    
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode MQTT message: {e}")
        except Exception as e:
            logger.error(f"Error processing MQTT message: {e}")
    
    async def connect(self) -> bool:
        """Connect to the MQTT broker."""
        if not _mqtt_available or self.client is None:
            logger.warning("MQTT not available. Running in mock mode.")
            return False
        
        try:
            self.client.connect(self.broker_host, self.broker_port, keepalive=60)
            self.client.loop_start()
            
            # Wait for connection
            for _ in range(10):
                if self.connected:
                    return True
                await asyncio.sleep(0.5)
            
            logger.error("Timeout waiting for MQTT connection")
            return False
        except Exception as e:
            logger.error(f"Failed to connect to MQTT broker: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from the MQTT broker."""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
            self.connected = False
            logger.info("Disconnected from MQTT broker")
    
    def register_sensor_callback(self, device_id: str, callback: Callable):
        """Register a callback for sensor data from a specific device."""
        self._sensor_callbacks[device_id] = callback
        logger.info(f"Registered sensor callback for device: {device_id}")
    
    def register_health_callback(self, device_id: str, callback: Callable):
        """Register a callback for health data from a specific device."""
        self._health_callbacks[device_id] = callback
        logger.info(f"Registered health callback for device: {device_id}")
    
    async def publish_alert(self, device_id: str, alert_data: Dict[str, Any]) -> bool:
        """
        Publish an alert to an edge device.
        
        Args:
            device_id: Target device identifier
            alert_data: Alert payload including type, message, feedback settings
        
        Returns:
            True if published successfully
        """
        topic = f"cares/alert/{device_id}"
        
        try:
            if self.client and self.connected:
                payload = json.dumps(alert_data)
                result = self.client.publish(topic, payload, qos=1)
                
                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    logger.info(f"Published alert to {topic}")
                    return True
                else:
                    logger.error(f"Failed to publish alert: {result.rc}")
                    return False
            else:
                # Mock mode - just log
                logger.info(f"[MOCK] Would publish alert to {topic}: {alert_data}")
                return True
        except Exception as e:
            logger.error(f"Error publishing alert: {e}")
            return False
    
    async def publish_config(self, device_id: str, config: Dict[str, Any]) -> bool:
        """
        Publish configuration update to an edge device.
        
        Args:
            device_id: Target device identifier
            config: Configuration payload
        
        Returns:
            True if published successfully
        """
        topic = f"cares/config/{device_id}"
        
        try:
            if self.client and self.connected:
                payload = json.dumps(config)
                result = self.client.publish(topic, payload, qos=1)
                return result.rc == mqtt.MQTT_ERR_SUCCESS
            else:
                logger.info(f"[MOCK] Would publish config to {topic}: {config}")
                return True
        except Exception as e:
            logger.error(f"Error publishing config: {e}")
            return False
    
    async def get_next_message(self, timeout: float = 5.0) -> Optional[Dict[str, Any]]:
        """
        Get the next message from the queue.
        
        Args:
            timeout: Maximum time to wait for a message
        
        Returns:
            Message dict or None if timeout
        """
        try:
            return await asyncio.wait_for(
                self._message_queue.get(),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            return None


# Singleton instance
_mqtt_service: Optional[MQTTService] = None


def get_mqtt_service() -> MQTTService:
    """Get or create the MQTT service singleton."""
    global _mqtt_service
    if _mqtt_service is None:
        from ..config import settings
        _mqtt_service = MQTTService(
            broker_host=settings.MQTT_BROKER_HOST,
            broker_port=settings.MQTT_BROKER_PORT,
            username=settings.MQTT_USERNAME,
            password=settings.MQTT_PASSWORD
        )
    return _mqtt_service
