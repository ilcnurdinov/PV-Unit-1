# PV-Unit-1
# AHU Emulator & ThingsBoard Dashboard

A local IoT stack that emulates an **Air Handling Unit (AHU)** — a supply/exhaust ventilation system — and visualizes its telemetry in **ThingsBoard Community Edition**.

## Overview

The project consists of two parts:

1. **ThingsBoard CE**, deployed locally via `docker-compose`, with persistent storage, environment-based configuration, and a restart policy.
2. **A Python emulator** that simulates an AHU device and streams telemetry to ThingsBoard over **MQTT**.

The emulator does not just generate random numbers — it models simple physical behavior over time:
- Supply air temperature gradually converges toward the setpoint (first-order approximation).
- Filter differential pressure increases steadily over time, simulating gradual filter clogging.
- Heating/cooling valve positions respond to the temperature error.
- Fan speeds drop to zero and an alarm is raised once the filter is considered clogged.

## Tech Stack

- **ThingsBoard CE** (Docker image `thingsboard/tb-postgres`)
- **PostgreSQL 15** as the ThingsBoard database backend
- **Docker Compose** for orchestration
- **Python 3** + `paho-mqtt` for the device emulator

## Project Structure

```
.
├── docker-compose.yml   # ThingsBoard + PostgreSQL stack
├── emulator.py          # AHU device emulator (MQTT telemetry publisher)
└── README.md
```

## Setup & Run

### 1. Start ThingsBoard

```bash
docker compose up -d
```

Wait for ThingsBoard to finish initializing (check logs: `docker compose logs -f thingsboard`), then open:

```
http://localhost:8080
```

Default tenant login: `tenant@thingsboard.org` / `tenant`

### 2. Create a device

In ThingsBoard: **Devices → + Add new device**, then copy its **Access Token** from the device's credentials tab.

### 3. Run the emulator

```bash
pip3 install paho-mqtt
```

Paste the access token into `emulator.py` (`ACCESS_TOKEN` variable), then:

```bash
python3 emulator.py
```

The emulator publishes telemetry to the `v1/devices/me/telemetry` MQTT topic every 3 seconds.

### 4. Build the dashboard

In ThingsBoard: **Dashboards → + Create new dashboard**, then add widgets bound to the device's telemetry keys:
- Time series charts for temperatures and filter differential pressure
- Value cards / gauges for fan speed, humidity, damper and valve positions
- Status/alarm indicators for `status`, `alarm`, `filter_clogged`

## Telemetry Parameters

| Key | Description |
|---|---|
| `temp_supply` | Supply air temperature, °C |
| `temp_outdoor` | Outdoor air temperature, °C |
| `setpoint` | Target temperature, °C |
| `fan_supply_rpm` | Supply fan speed, RPM |
| `fan_exhaust_rpm` | Exhaust fan speed, RPM |
| `filter_dp` | Filter differential pressure, Pa |
| `damper_pos` | Air damper position, % |
| `valve_heat_pos` | Heating valve position, % |
| `valve_cool_pos` | Cooling valve position, % |
| `humidity` | Relative humidity, % |
| `status` | `RUN` / `STOP` |
| `alarm` | Boolean alarm flag |
| `filter_clogged` | Boolean filter-clogging flag |

## Configuration Notes

- Data persistence is handled via named Docker volumes (`tb-postgres-data`, `tb-data`, `tb-logs`), so data survives `docker compose down` / `up`.
- Restart policy is set to `unless-stopped` for both services.
- ThingsBoard's queue type is set to `in-memory` for simplicity in a local single-node setup.
