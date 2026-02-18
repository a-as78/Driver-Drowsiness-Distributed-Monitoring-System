import os
from dataclasses import dataclass


@dataclass
class Settings:
    device_id: str = os.getenv("SENSOR_DEVICE_ID", "sensor-default")
    vehicle_id: str = os.getenv("SENSOR_VEHICLE_ID", "vehicle-default")
    mqtt_broker: str = os.getenv("SENSOR_MQTT_BROKER", "localhost")
    mqtt_port: int = int(os.getenv("SENSOR_MQTT_PORT", "1883"))
    interval_sec: float = float(os.getenv("SENSOR_INTERVAL_SEC", "2"))


settings = Settings()
