from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.metrics import record_telemetry
from app.models import DeviceSnapshot, Telemetry
from app.store import TelemetryStore

app = FastAPI(title="STB Fleet Observability Platform", version="1.0.0")
store = TelemetryStore()

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", response_class=HTMLResponse)
def dashboard() -> str:
    with open("app/templates/index.html", encoding="utf-8") as page:
        return page.read()


@app.post("/api/telemetry", response_model=DeviceSnapshot)
def ingest_telemetry(telemetry: Telemetry) -> DeviceSnapshot:
    snapshot = store.ingest(telemetry)
    record_telemetry(snapshot)
    return snapshot


@app.get("/api/devices")
def get_devices() -> list[DeviceSnapshot]:
    return store.devices()


@app.get("/api/summary")
def get_summary() -> dict:
    return store.summary()


@app.get("/api/alerts")
def get_alerts(limit: int = Query(default=50, ge=1, le=300)) -> list:
    return store.alerts()[:limit]


@app.get("/api/logs")
def get_logs(limit: int = Query(default=80, ge=1, le=500)) -> list:
    return store.logs()[:limit]


@app.get("/api/timeseries")
def get_timeseries(device_id: str) -> list[Telemetry]:
    return store.timeseries(device_id)


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

