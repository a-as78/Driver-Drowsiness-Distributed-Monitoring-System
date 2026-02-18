from fastapi import APIRouter, HTTPException, Query, Request

from app.models import ConfigUpdate, HealthResponse, ManagerConfig, TelemetryMessage
from app.state import FleetState

router = APIRouter()


def _get_state(request: Request) -> FleetState:
    return request.app.state.fleet_state


def _get_config(request: Request) -> ManagerConfig:
    return request.app.state.manager_config


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse()


@router.get("/api/v1/vehicles")
def list_vehicles(request: Request):
    return _get_state(request).list_vehicles()


@router.get("/api/v1/vehicles/{vehicle_id}")
def get_vehicle(vehicle_id: str, request: Request):
    vehicle = _get_state(request).get_vehicle(vehicle_id)
    if vehicle is None:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle


@router.get("/api/v1/alerts")
def list_alerts(request: Request, limit: int = Query(default=50, ge=1, le=500)):
    return _get_state(request).list_alerts(limit)


@router.post("/api/v1/config", response_model=ManagerConfig)
def update_config(update: ConfigUpdate, request: Request):
    config = _get_config(request)

    if update.alertness_threshold is not None:
        config.alertness_threshold = update.alertness_threshold
    if update.alerts_enabled is not None:
        config.alerts_enabled = update.alerts_enabled
    if update.default_sampling_interval_sec is not None:
        config.default_sampling_interval_sec = update.default_sampling_interval_sec

    return config


@router.post("/api/v1/telemetry")
def ingest_telemetry(payload: TelemetryMessage, request: Request):
    state = _get_state(request)
    config = _get_config(request)

    command = state.ingest_telemetry(payload, config)
    bridge = request.app.state.mqtt_bridge
    if command is not None and bridge is not None:
        bridge.publish_alert_command(command)

    return {"ingested": True, "commandIssued": command is not None}
