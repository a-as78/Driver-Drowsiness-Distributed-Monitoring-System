# Distributed Driver Monitoring and Alert Management

A distributed IoT system that simulates real-time driver drowsiness detection across a fleet of vehicles. Sensors publish alertness telemetry over MQTT, a central manager evaluates driver state and raises alerts, actuators respond to alert commands, and a web dashboard provides live fleet monitoring and control.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Services](#services)
- [MQTT Topics](#mqtt-topics)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Running the Project](#running-the-project)
- [Web Dashboard](#web-dashboard)
- [CLI Observer](#cli-observer)
- [Running Tests](#running-tests)

---

## Project Overview

The system models a fleet of vehicles where each vehicle has:

- A **sensor** that continuously measures driver alertness and publishes it over MQTT
- An **actuator** that receives alert commands (e.g. trigger an alarm) over MQTT
- A connection to a central **manager** that tracks fleet state and decides when to raise or clear alerts

A **web dashboard** (observer UI) lets operators monitor the fleet in real time, view alert history, adjust thresholds, and inject simulated telemetry for testing.

### Driver States

| State | Alertness Score | Meaning |
|---|---|---|
| `ALERT` | ≥ 0.55 | Driver is fully awake |
| `UNCERTAIN` | 0.35 – 0.54 | Borderline — monitoring closely |
| `DROWSY` | < 0.35 | Driver is drowsy — alert triggered |

An alert is **raised** when the manager receives a DROWSY reading while no alert is active, and **cleared** when a non-drowsy reading arrives while an alert is active.

---

## Architecture

```
  Sensor (MQTT publisher)
       |
       |  fleet/{vehicleId}/sensor/driver
       v
  MQTT Broker (Mosquitto)
       |
       v
  Manager (FastAPI)
   - Tracks fleet state in memory
   - Raises / clears alert events
   - Exposes REST API for observers
       |
       |  fleet/{vehicleId}/actuator/alert
       v
  Actuator (MQTT subscriber)
   - Applies ALERT_ON / ALERT_OFF commands

  Observer UI (browser)  ──HTTP──>  Manager REST API
  Observer CLI           ──HTTP──>  Manager REST API
```

### Data Flow

| Path | Description |
|---|---|
| Telemetry | `Sensor → MQTT → Manager` |
| Alert command | `Manager → MQTT → Actuator` |
| Fleet status | `Observer → GET /api/v1/vehicles → Manager` |
| Configuration | `Observer → POST /api/v1/config → Manager` |

---

## Project Structure

```
DriverDrowsiness/
├── docker-compose.yml          # Orchestrates all services
├── Makefile                    # Convenience commands
├── .env.example                # Environment variable template
│
├── services/
│   ├── manager/                # Central state manager (FastAPI)
│   │   ├── app/
│   │   │   ├── main.py         # FastAPI app + startup
│   │   │   ├── routes.py       # REST endpoints
│   │   │   ├── models.py       # Pydantic data models
│   │   │   ├── state.py        # In-memory fleet state
│   │   │   ├── mqtt.py         # MQTT bridge (pub/sub)
│   │   │   └── config.py       # Environment settings
│   │   ├── tests/
│   │   │   └── test_health.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   │
│   ├── sensor-simulator/       # Emulated driver sensor
│   │   ├── app/
│   │   │   ├── main.py         # Generates + publishes telemetry
│   │   │   └── config.py       # Device/vehicle ID, interval
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   │
│   ├── actuator-simulator/     # Emulated in-vehicle alert unit
│   │   ├── app/
│   │   │   ├── main.py         # Subscribes to commands, applies them
│   │   │   └── config.py       # Device/vehicle ID
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   │
│   ├── observer-ui/            # Web dashboard (FastAPI + HTML)
│   │   ├── app/
│   │   │   ├── main.py         # Serves UI + proxies API calls
│   │   │   └── static/
│   │   │       └── index.html  # Single-page dashboard
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   │
│   └── observer-cli/           # Command-line observer tool
│       ├── app/
│       │   └── main.py         # CLI with subcommands
│       ├── requirements.txt
│       └── Dockerfile
│
├── shared/
│   └── contracts/              # JSON Schema message contracts
│       ├── driver_telemetry.schema.json
│       ├── alert_command.schema.json
│       └── config_update.schema.json
│
├── infra/
│   └── mosquitto/
│       └── mosquitto.conf      # MQTT broker configuration
│
└── docs/
    ├── architecture.md
    └── api-contracts.md
```

---

## Services

| Service | Port | Description |
|---|---|---|
| `mqtt` | 1883 | Eclipse Mosquitto MQTT broker |
| `manager` | 8000 | Central REST API + MQTT bridge |
| `sensor_vehicle_1` | — | Sensor for vehicle-1 (publishes every 2s) |
| `sensor_vehicle_2` | — | Sensor for vehicle-2 (publishes every 2s) |
| `actuator_vehicle_1` | — | Actuator for vehicle-1 (subscribes to commands) |
| `actuator_vehicle_2` | — | Actuator for vehicle-2 (subscribes to commands) |
| `observer_ui` | 3000 | Web dashboard |
| `observer_cli` | — | CLI tool (optional, profile: `tools`) |

---

## MQTT Topics

| Topic | Direction | Description |
|---|---|---|
| `fleet/{vehicleId}/sensor/driver` | Sensor → Manager | Driver telemetry payload |
| `fleet/{vehicleId}/actuator/alert` | Manager → Actuator | Alert command (ALERT_ON / ALERT_OFF) |

**QoS level:** 1 (at least once delivery)

---

## API Reference

All endpoints are on the manager at `http://localhost:8000`.

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health probe — returns `{"status": "ok"}` |
| `GET` | `/api/v1/vehicles` | List all vehicles with current status |
| `GET` | `/api/v1/vehicles/{vehicle_id}` | Get one vehicle's status |
| `GET` | `/api/v1/alerts?limit=50` | Alert history, latest first |
| `POST` | `/api/v1/config` | Update runtime configuration |
| `POST` | `/api/v1/telemetry` | HTTP fallback — inject telemetry directly |

### Vehicle Status Response

```json
{
  "vehicleId": "vehicle-1",
  "lastDeviceId": "sensor-v1",
  "lastTimestamp": "2026-02-15T10:00:00Z",
  "alertnessScore": 0.82,
  "driverState": "ALERT",
  "activeAlert": false
}
```

### Alert Event Response

```json
{
  "id": "a3f2c1d0-...",
  "vehicleId": "vehicle-1",
  "timestamp": "2026-02-15T10:00:05Z",
  "status": "RAISED",
  "reason": "Driver is drowsy"
}
```

---

## Configuration

Copy the example environment file before running:

```bash
cp .env.example .env
```

| Variable | Default | Description |
|---|---|---|
| `MANAGER_ALERT_THRESHOLD` | `0.45` | Alertness score below this triggers a DROWSY alert |
| `MANAGER_ALERTS_ENABLED` | `true` | Enable or disable alert generation globally |

Runtime configuration can also be updated live via the dashboard or the API without restarting:

```bash
curl -X POST http://localhost:8000/api/v1/config \
  -H "Content-Type: application/json" \
  -d '{"alertnessThreshold": 0.5, "alertsEnabled": true, "defaultSamplingIntervalSec": 2}'
```

---

## Running the Project

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### Start all services

```bash
cp .env.example .env   # only needed once
make up
```

This builds all images and starts:
- MQTT broker
- Manager API
- 2 sensor simulators
- 2 actuator simulators
- Web dashboard

### Useful commands

```bash
make up             # build and start all services (detached)
make down           # stop and remove all containers
make logs           # stream logs from all services
make ps             # show running containers and their status
make test-manager   # run manager unit tests
```

### Stop cleanly

```bash
make down
```

> **Note:** Always use `make down` to stop the stack. Using `Ctrl+C` on `docker compose up` (non-detached) can leave port bindings allocated, causing a "port already in use" error on the next start. If that happens, run `make down` followed by `make up`.

---

## Web Dashboard

Once the stack is running, open:

**[http://localhost:3000](http://localhost:3000)**

### Dashboard Tabs

#### Fleet Monitor
- Live vehicle cards that refresh every 2 seconds
- Color-coded alertness score bars (green → yellow → red)
- ALERT / UNCERTAIN / DROWSY state badges
- Active alert indicator with pulsing red border
- Fleet-wide stats bar (total vehicles, active alerts, state counts)

#### Alert History
- Chronological log of all RAISED and CLEARED alert events
- Configurable limit (20 / 50 / 100 / 500 entries)
- Red badge on the tab shows active alert count

#### Configuration
- Adjust **alertness threshold** (slider, 0.0 – 1.0)
- Toggle **alerts enabled** globally
- Set **sampling interval** (seconds)
- Changes apply immediately to the running manager

#### Simulate
Add virtual vehicles that automatically send telemetry — no Docker sensor needed.

1. Click **Add Vehicle**
2. Enter a Vehicle ID (auto-suggested) and choose a simulation mode
3. The vehicle starts publishing telemetry every 2 seconds automatically

| Mode | Behavior |
|---|---|
| **Realistic** | 75% alert / 10% uncertain / 15% drowsy (matches real sensor distribution) |
| **Always Alert** | Score 0.65–1.0, stays green |
| **Always Drowsy** | Score 0.05–0.35, triggers an alert immediately |
| **Cycling** | Alternates between alert and drowsy every 12 seconds |
| **Degrading** | Gradually decreases from 0.95 → 0.05, then resets |

Each vehicle card has **Pause / Resume** and **Remove** controls, and a live mode selector.

---

## CLI Observer

The observer CLI is available as an optional Docker profile:

```bash
# Start the CLI container
docker compose --profile tools up -d observer_cli

# Enter the container
docker compose exec observer_cli sh

# Available commands inside the container:
python -m app.main status                          # list all vehicles
python -m app.main vehicle vehicle-1               # single vehicle status
python -m app.main alerts --limit 20               # recent alerts
python -m app.main config --threshold 0.5          # update threshold
python -m app.main config --alerts-enabled false   # disable alerts
python -m app.main config --sampling-interval 5    # set interval
```

---

## Running Tests

```bash
make test-manager
```

This runs the manager's test suite inside a container using `pytest`.
