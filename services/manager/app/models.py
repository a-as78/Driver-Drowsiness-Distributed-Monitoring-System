from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class DriverState(str, Enum):
    ALERT = "ALERT"
    DROWSY = "DROWSY"
    UNCERTAIN = "UNCERTAIN"


class AlertCommandType(str, Enum):
    ALERT_ON = "ALERT_ON"
    ALERT_OFF = "ALERT_OFF"


class AlertEventStatus(str, Enum):
    RAISED = "RAISED"
    CLEARED = "CLEARED"


class TelemetryMessage(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    device_id: str = Field(alias="deviceId", min_length=1)
    vehicle_id: str = Field(alias="vehicleId", min_length=1)
    timestamp: datetime
    alertness_score: float = Field(alias="alertnessScore", ge=0, le=1)
    driver_state: DriverState = Field(alias="driverState")


class AlertCommand(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    device_id: str = Field(alias="deviceId", min_length=1)
    vehicle_id: str = Field(alias="vehicleId", min_length=1)
    timestamp: datetime
    command: AlertCommandType
    reason: str


class AlertEvent(BaseModel):
    id: str
    vehicle_id: str = Field(alias="vehicleId")
    timestamp: datetime
    status: AlertEventStatus
    reason: str


class VehicleStatus(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    vehicle_id: str = Field(alias="vehicleId")
    last_device_id: str = Field(alias="lastDeviceId")
    last_timestamp: datetime = Field(alias="lastTimestamp")
    alertness_score: float = Field(alias="alertnessScore", ge=0, le=1)
    driver_state: DriverState = Field(alias="driverState")
    active_alert: bool = Field(alias="activeAlert")


class ConfigUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    alertness_threshold: float | None = Field(default=None, alias="alertnessThreshold", ge=0, le=1)
    alerts_enabled: bool | None = Field(default=None, alias="alertsEnabled")
    default_sampling_interval_sec: int | None = Field(
        default=None,
        alias="defaultSamplingIntervalSec",
        ge=1,
    )


class ManagerConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    alertness_threshold: float = Field(default=0.45, alias="alertnessThreshold", ge=0, le=1)
    alerts_enabled: bool = Field(default=True, alias="alertsEnabled")
    default_sampling_interval_sec: int = Field(default=2, alias="defaultSamplingIntervalSec", ge=1)


class HealthResponse(BaseModel):
    status: str = "ok"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
