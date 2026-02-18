from datetime import datetime, timezone
from threading import RLock
from uuid import uuid4

from app.models import (
    AlertCommand,
    AlertCommandType,
    AlertEvent,
    AlertEventStatus,
    DriverState,
    ManagerConfig,
    TelemetryMessage,
    VehicleStatus,
)


class FleetState:
    def __init__(self) -> None:
        self._lock = RLock()
        self._vehicles: dict[str, VehicleStatus] = {}
        self._alerts: list[AlertEvent] = []

    def ingest_telemetry(
        self,
        telemetry: TelemetryMessage,
        config: ManagerConfig,
    ) -> AlertCommand | None:
        with self._lock:
            previous = self._vehicles.get(telemetry.vehicle_id)
            was_active = previous.active_alert if previous else False

            is_drowsy = (
                telemetry.driver_state == DriverState.DROWSY
                or telemetry.alertness_score < config.alertness_threshold
            )

            self._vehicles[telemetry.vehicle_id] = VehicleStatus(
                vehicleId=telemetry.vehicle_id,
                lastDeviceId=telemetry.device_id,
                lastTimestamp=telemetry.timestamp,
                alertnessScore=telemetry.alertness_score,
                driverState=telemetry.driver_state,
                activeAlert=was_active,
            )

            if not config.alerts_enabled:
                return None

            if not was_active and is_drowsy:
                self._vehicles[telemetry.vehicle_id].active_alert = True
                event = AlertEvent(
                    id=str(uuid4()),
                    vehicleId=telemetry.vehicle_id,
                    timestamp=datetime.now(timezone.utc),
                    status=AlertEventStatus.RAISED,
                    reason="Driver is drowsy",
                )
                self._alerts.append(event)
                return AlertCommand(
                    deviceId=f"actuator-{telemetry.vehicle_id}",
                    vehicleId=telemetry.vehicle_id,
                    timestamp=datetime.now(timezone.utc),
                    command=AlertCommandType.ALERT_ON,
                    reason=event.reason,
                )

            if was_active and not is_drowsy:
                self._vehicles[telemetry.vehicle_id].active_alert = False
                event = AlertEvent(
                    id=str(uuid4()),
                    vehicleId=telemetry.vehicle_id,
                    timestamp=datetime.now(timezone.utc),
                    status=AlertEventStatus.CLEARED,
                    reason="Driver status returned to normal",
                )
                self._alerts.append(event)
                return AlertCommand(
                    deviceId=f"actuator-{telemetry.vehicle_id}",
                    vehicleId=telemetry.vehicle_id,
                    timestamp=datetime.now(timezone.utc),
                    command=AlertCommandType.ALERT_OFF,
                    reason=event.reason,
                )

            return None

    def list_vehicles(self) -> list[VehicleStatus]:
        with self._lock:
            return sorted(self._vehicles.values(), key=lambda v: v.vehicle_id)

    def get_vehicle(self, vehicle_id: str) -> VehicleStatus | None:
        with self._lock:
            return self._vehicles.get(vehicle_id)

    def list_alerts(self, limit: int = 50) -> list[AlertEvent]:
        with self._lock:
            return list(reversed(self._alerts[-limit:]))
