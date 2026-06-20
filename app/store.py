from collections import defaultdict, deque
from threading import Lock

from app.alerting import derive_logs, derive_status, evaluate_alerts
from app.models import Alert, DeviceLog, DeviceSnapshot, Telemetry


class TelemetryStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self._devices: dict[str, DeviceSnapshot] = {}
        self._alerts: deque[Alert] = deque(maxlen=300)
        self._logs: deque[DeviceLog] = deque(maxlen=500)
        self._timeseries: dict[str, deque[Telemetry]] = defaultdict(lambda: deque(maxlen=120))

    def ingest(self, telemetry: Telemetry) -> DeviceSnapshot:
        alerts = evaluate_alerts(telemetry)
        logs = derive_logs(telemetry)
        status = derive_status(alerts)
        snapshot = DeviceSnapshot(telemetry=telemetry, status=status, active_alerts=alerts)

        with self._lock:
            self._devices[telemetry.device_id] = snapshot
            self._timeseries[telemetry.device_id].append(telemetry)
            self._alerts.extendleft(alerts)
            self._logs.extendleft(logs)
        return snapshot

    def devices(self) -> list[DeviceSnapshot]:
        with self._lock:
            return sorted(self._devices.values(), key=lambda item: item.telemetry.device_id)

    def alerts(self) -> list[Alert]:
        with self._lock:
            return list(self._alerts)

    def logs(self) -> list[DeviceLog]:
        with self._lock:
            return list(self._logs)

    def timeseries(self, device_id: str) -> list[Telemetry]:
        with self._lock:
            return list(self._timeseries[device_id])

    def summary(self) -> dict:
        devices = self.devices()
        total = len(devices)
        by_region: dict[str, dict[str, int]] = {}
        by_firmware: dict[str, dict[str, int]] = {}
        for snapshot in devices:
            telemetry = snapshot.telemetry
            by_region.setdefault(telemetry.region, {"healthy": 0, "warning": 0, "critical": 0, "total": 0})
            by_region[telemetry.region][snapshot.status.value] += 1
            by_region[telemetry.region]["total"] += 1
            by_firmware.setdefault(telemetry.firmware_version, {"healthy": 0, "warning": 0, "critical": 0, "total": 0})
            by_firmware[telemetry.firmware_version][snapshot.status.value] += 1
            by_firmware[telemetry.firmware_version]["total"] += 1

        return {
            "total_devices": total,
            "healthy": sum(1 for item in devices if item.status.value == "healthy"),
            "warning": sum(1 for item in devices if item.status.value == "warning"),
            "critical": sum(1 for item in devices if item.status.value == "critical"),
            "active_alerts": len(self.alerts()),
            "regions": by_region,
            "firmware": by_firmware,
        }

