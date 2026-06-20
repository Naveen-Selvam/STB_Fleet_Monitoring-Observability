from datetime import datetime, timezone
from uuid import uuid4

from app.models import Alert, DeviceLog, HealthStatus, Telemetry


def evaluate_alerts(telemetry: Telemetry) -> list[Alert]:
    rules = [
        ("critical", "HighPacketLoss", "Packet loss is degrading stream quality", telemetry.packet_loss, 5.0),
        ("warning", "LowSignalStrength", "Signal strength is below safe operating range", 45.0 - telemetry.signal_strength, 0.0),
        ("critical", "DeviceOverheating", "Device temperature is above safe threshold", telemetry.temperature, 82.0),
        ("warning", "RebootSpike", "Repeated reboots detected", telemetry.reboot_count, 3.0),
        ("warning", "StreamingDegradation", "Buffering or slow channel switching detected", max(telemetry.buffering_events, telemetry.channel_switch_ms / 500), 5.0),
        ("critical", "AppCrashSpike", "Application crash spike detected", telemetry.app_crash_count, 2.0),
    ]
    alerts: list[Alert] = []
    now = datetime.now(timezone.utc)

    for severity, rule, message, value, threshold in rules:
        should_alert = value > threshold
        if rule == "LowSignalStrength":
            should_alert = telemetry.signal_strength < 45.0
            value = telemetry.signal_strength
            threshold = 45.0
        if should_alert:
            alerts.append(
                Alert(
                    id=str(uuid4()),
                    device_id=telemetry.device_id,
                    region=telemetry.region,
                    firmware_version=telemetry.firmware_version,
                    severity=severity,
                    rule=rule,
                    message=message,
                    value=round(float(value), 2),
                    threshold=threshold,
                    timestamp=now,
                )
            )
    return alerts


def derive_status(alerts: list[Alert]) -> HealthStatus:
    if any(alert.severity == "critical" for alert in alerts):
        return HealthStatus.critical
    if alerts:
        return HealthStatus.warning
    return HealthStatus.healthy


def derive_logs(telemetry: Telemetry) -> list[DeviceLog]:
    now = datetime.now(timezone.utc)
    events: list[tuple[str, str, str]] = []

    if telemetry.app_crash_count:
        events.append(("error", "APP_CRASH", f"{telemetry.app_crash_count} app crashes reported"))
    if telemetry.reboot_count > 1:
        events.append(("warning", "REBOOT", f"{telemetry.reboot_count} reboots observed"))
    if telemetry.playback_failures:
        events.append(("error", "PLAYBACK_FAILURE", f"{telemetry.playback_failures} playback failures"))
    if telemetry.signal_strength < 45:
        events.append(("warning", "WEAK_SIGNAL", f"Signal strength dropped to {telemetry.signal_strength:.1f}%"))
    if telemetry.temperature > 82:
        events.append(("error", "OVERHEAT", f"Temperature reached {telemetry.temperature:.1f} C"))

    return [
        DeviceLog(
            id=str(uuid4()),
            device_id=telemetry.device_id,
            region=telemetry.region,
            level=level,
            event_type=event_type,
            message=message,
            timestamp=now,
        )
        for level, event_type, message in events
    ]

