import json
import logging
from typing import Callable

import paho.mqtt.client as mqtt
from pydantic import ValidationError

from app.models import AlertCommand, ManagerConfig, TelemetryMessage
from app.state import FleetState

logger = logging.getLogger(__name__)


class MQTTBridge:
    def __init__(
        self,
        broker_host: str,
        broker_port: int,
        state: FleetState,
        get_config: Callable[[], ManagerConfig],
    ) -> None:
        self._broker_host = broker_host
        self._broker_port = broker_port
        self._state = state
        self._get_config = get_config

        try:
            self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="manager-service")
        except AttributeError:
            self._client = mqtt.Client(client_id="manager-service")

        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message

    def start(self) -> None:
        try:
            self._client.connect(self._broker_host, self._broker_port, keepalive=30)
            self._client.loop_start()
            logger.info("Connected to MQTT broker %s:%s", self._broker_host, self._broker_port)
        except Exception as exc:  # noqa: BLE001
            logger.warning("MQTT connection failed (%s). Service continues without broker.", exc)

    def stop(self) -> None:
        try:
            self._client.loop_stop()
            self._client.disconnect()
        except Exception:  # noqa: BLE001
            pass

    def publish_alert_command(self, command: AlertCommand) -> None:
        topic = f"fleet/{command.vehicle_id}/actuator/alert"
        payload = json.dumps(command.model_dump(by_alias=True, mode="json"))
        self._client.publish(topic, payload=payload, qos=1)
        logger.info("Published alert command to %s", topic)

    def _on_connect(self, client, userdata, flags, reason_code, properties=None) -> None:  # noqa: ANN001
        if reason_code != 0:
            logger.warning("MQTT connect returned non-zero reason code: %s", reason_code)
            return

        client.subscribe("fleet/+/sensor/driver", qos=1)
        logger.info("Subscribed to fleet telemetry topics")

    def _on_message(self, client, userdata, msg) -> None:  # noqa: ANN001
        try:
            body = json.loads(msg.payload.decode("utf-8"))
            telemetry = TelemetryMessage.model_validate(body)
        except (json.JSONDecodeError, ValidationError) as exc:
            logger.warning("Discarded invalid telemetry payload: %s", exc)
            return

        command = self._state.ingest_telemetry(telemetry, self._get_config())
        if command is not None:
            self.publish_alert_command(command)
