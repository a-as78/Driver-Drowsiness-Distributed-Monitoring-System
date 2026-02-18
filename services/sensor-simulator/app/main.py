import json
import logging
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_sample() -> tuple[float, str]:
    roll = random.random()
    if roll < 0.15:
        return round(random.uniform(0.0, 0.35), 3), "DROWSY"
    if roll < 0.25:
        return round(random.uniform(0.35, 0.55), 3), "UNCERTAIN"
    return round(random.uniform(0.55, 1.0), 3), "ALERT"


def build_client() -> mqtt.Client:
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=settings.device_id)
    except AttributeError:
        client = mqtt.Client(client_id=settings.device_id)
    return client


def main() -> None:
    topic = f"fleet/{settings.vehicle_id}/sensor/driver"
    client = build_client()

    while True:
        try:
            client.connect(settings.mqtt_broker, settings.mqtt_port, keepalive=30)
            client.loop_start()
            logger.info("Connected to MQTT broker %s:%s", settings.mqtt_broker, settings.mqtt_port)
            break
        except Exception as exc:  # noqa: BLE001
            logger.warning("MQTT connection failed (%s), retrying in 3s", exc)
            time.sleep(3)

    try:
        while True:
            score, state = generate_sample()
            payload = {
                "deviceId": settings.device_id,
                "vehicleId": settings.vehicle_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "alertnessScore": score,
                "driverState": state,
            }
            client.publish(topic, json.dumps(payload), qos=1)
            logger.info("Published telemetry to %s: %s", topic, payload)
            time.sleep(settings.interval_sec)
    except KeyboardInterrupt:
        logger.info("Stopping sensor simulator")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
