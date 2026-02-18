import os
from dataclasses import dataclass


@dataclass
class Settings:
    mqtt_broker: str = os.getenv("MANAGER_MQTT_BROKER", "localhost")
    mqtt_port: int = int(os.getenv("MANAGER_MQTT_PORT", "1883"))
    alertness_threshold: float = float(os.getenv("MANAGER_ALERT_THRESHOLD", "0.45"))
    alerts_enabled: bool = os.getenv("MANAGER_ALERTS_ENABLED", "true").lower() == "true"


settings = Settings()
