# API Contracts (Manager)

## Endpoints

- `GET /health`
  - Health probe.

- `GET /api/v1/vehicles`
  - Returns current status for all vehicles.

- `GET /api/v1/vehicles/{vehicle_id}`
  - Returns current status for one vehicle.

- `GET /api/v1/alerts?limit=50`
  - Returns alert history (latest first).

- `POST /api/v1/config`
  - Updates runtime configuration.

- `POST /api/v1/telemetry`
  - HTTP fallback ingest path (useful for tests).

## Config payload

```json
{
  "alertnessThreshold": 0.45,
  "alertsEnabled": true,
  "defaultSamplingIntervalSec": 2
}
```
