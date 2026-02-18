import os
from dataclasses import dataclass


@dataclass
class Settings:
    device_id: str = os.getenv("ACTUATOR_DEVICE_ID", "actuator-default")
    vehicle_id: str = os.getenv("ACTUATOR_VEHICLE_ID", "vehicle-default")
    mqtt_broker: str = os.getenv("ACTUATOR_MQTT_BROKER", "localhost")
    mqtt_port: int = int(os.getenv("ACTUATOR_MQTT_PORT", "1883"))


settings = Settings()
