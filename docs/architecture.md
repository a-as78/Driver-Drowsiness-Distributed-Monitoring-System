# Architecture (Skeleton)

## High-level design

- **Telemetry path**: `Sensor -> MQTT -> Manager`
- **Action path**: `Manager -> MQTT -> Actuator`
- **Observer path**: `Observer CLI/App -> HTTP API -> Manager`
- **Config path**: `Observer -> HTTP API -> Manager runtime config`

## Core responsibilities

- **Sensor simulator**
  - Publishes `alertnessScore` and `driverState` per vehicle.
  - Can later receive config commands (sampling interval, enable/disable).

- **Manager**
  - Tracks latest status for each vehicle.
  - Raises/clears alert lifecycle events.
  - Publishes actuator commands when alerts are raised/cleared.
  - Exposes observer API for status/configuration.

- **Actuator simulator**
  - Subscribes to command topics.
  - Applies alert on/off commands.

- **Observer**
  - Queries fleet status and active/recent alerts.
  - Updates threshold and feature flags.

## MQTT topic convention (initial)

- Telemetry in: `fleet/{vehicleId}/sensor/driver`
- Alert commands out: `fleet/{vehicleId}/actuator/alert`

## Deployment

Docker Compose launches:

- one MQTT broker,
- one manager service,
- two sensor simulators,
- two actuator simulators,
- optional observer CLI container.
