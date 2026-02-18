import json
import logging
import time

import paho.mqtt.client as mqtt

from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Actuator:
    def __init__(self) -> None:
        self.alert_active = False

    def apply_command(self, command: str, reason: str) -> None:
        if command == "ALERT_ON":
            self.alert_active = True
        elif command == "ALERT_OFF":
            self.alert_active = False
        logger.info(
            "Actuator %s (%s) command=%s active=%s reason=%s",
            settings.device_id,
            settings.vehicle_id,
            command,
            self.alert_active,
            reason,
        )


def build_client() -> mqtt.Client:
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=settings.device_id)
    except AttributeError:
        client = mqtt.Client(client_id=settings.device_id)
    return client


def main() -> None:
    actuator = Actuator()
    topic = f"fleet/{settings.vehicle_id}/actuator/alert"

    def on_connect(client, userdata, flags, reason_code, properties=None) -> None:  # noqa: ANN001
        if reason_code == 0:
            client.subscribe(topic, qos=1)
            logger.info("Subscribed to %s", topic)
        else:
            logger.warning("Connect failed with code %s", reason_code)

    def on_message(client, userdata, msg) -> None:  # noqa: ANN001
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
            actuator.apply_command(payload.get("command", ""), payload.get("reason", ""))
        except json.JSONDecodeError:
            logger.warning("Invalid command payload: %s", msg.payload)

    client = build_client()
    client.on_connect = on_connect
    client.on_message = on_message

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
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping actuator simulator")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
