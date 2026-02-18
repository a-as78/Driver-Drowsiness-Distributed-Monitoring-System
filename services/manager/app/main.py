import logging

from fastapi import FastAPI

from app.config import settings
from app.models import ManagerConfig
from app.mqtt import MQTTBridge
from app.routes import router
from app.state import FleetState

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Driver Drowsiness Manager",
    version="0.1.0",
    description="Central state and alert manager for distributed driver monitoring.",
)
app.include_router(router)


@app.on_event("startup")
def startup_event() -> None:
    app.state.fleet_state = FleetState()
    app.state.manager_config = ManagerConfig(
        alertnessThreshold=settings.alertness_threshold,
        alertsEnabled=settings.alerts_enabled,
        defaultSamplingIntervalSec=2,
    )

    bridge = MQTTBridge(
        broker_host=settings.mqtt_broker,
        broker_port=settings.mqtt_port,
        state=app.state.fleet_state,
        get_config=lambda: app.state.manager_config,
    )
    bridge.start()
    app.state.mqtt_bridge = bridge


@app.on_event("shutdown")
def shutdown_event() -> None:
    bridge = getattr(app.state, "mqtt_bridge", None)
    if bridge is not None:
        bridge.stop()
