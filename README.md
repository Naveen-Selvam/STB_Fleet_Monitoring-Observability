# STB Fleet Observability Dashboard

A cloud-native monitoring and observability platform for Set-Top Box fleets. It ingests real-time telemetry, exposes Prometheus metrics, visualizes device health, detects service degradation, and raises alerts before customers experience playback failures.

## Features

- Real-time STB telemetry ingestion over HTTP
- Live device health dashboard with regional and firmware filters
- Metrics for CPU, memory, temperature, signal strength, packet loss, uptime, buffering, app crashes, reboot count, and channel switch latency
- Crash, reboot, playback, signal, overheating, and firmware log events
- Alert evaluation for high packet loss, weak signal, overheating, reboot spikes, crash spikes, and degraded streaming
- Region-wise and firmware-wise health analysis
- Prometheus metrics endpoint at `/metrics`
- Grafana dashboard provisioning
- Docker Compose and Kubernetes deployment manifests
- Built-in fleet simulator for local demos

## Architecture

```text
STB Simulator / Devices
        |
        v
FastAPI Telemetry API ---- /metrics ---- Prometheus ---- Grafana
        |
        v
Static Live Dashboard
```

## Quick Start

### Run locally

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

- Dashboard: http://localhost:8000
- API docs: http://localhost:8000/docs
- Metrics: http://localhost:8000/metrics

Start the telemetry simulator in another terminal:

```bash
source .venv/bin/activate
python simulator/stb_simulator.py
```

### Run with Docker Compose

```bash
docker compose up --build
```

Open:

- Dashboard: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

Grafana login defaults to `admin` / `admin`.

### Deploy to Kubernetes

```bash
kubectl apply -f k8s/
```

## API

### Submit telemetry

`POST /api/telemetry`

```json
{
  "device_id": "stb-mumbai-001",
  "region": "Mumbai",
  "firmware_version": "v5.2.1",
  "network_type": "fiber",
  "cpu_usage": 54.2,
  "memory_usage": 68.1,
  "temperature": 61.4,
  "signal_strength": 78.5,
  "packet_loss": 1.2,
  "uptime_seconds": 482000,
  "reboot_count": 1,
  "buffering_events": 0,
  "channel_switch_ms": 720,
  "app_crash_count": 0,
  "playback_failures": 0
}
```

### Read fleet state

- `GET /api/summary`
- `GET /api/devices`
- `GET /api/alerts`
- `GET /api/logs`
- `GET /api/timeseries?device_id=stb-mumbai-001`

## Alert Rules

| Alert | Condition |
| --- | --- |
| HighPacketLoss | Packet loss above 5% |
| LowSignalStrength | Signal strength below 45% |
| DeviceOverheating | Temperature above 82 C |
| RebootSpike | Reboot count above 3 |
| StreamingDegradation | Buffering events above 4 or channel switch time above 2500 ms |
| AppCrashSpike | App crash count above 2 |

## Project Layout

```text
app/                  FastAPI backend and static dashboard
simulator/            Realistic STB telemetry generator
prometheus/           Prometheus scrape configuration
grafana/              Datasource and dashboard provisioning
k8s/                  Kubernetes manifests
docs/                 Architecture notes
```
