from datetime import datetime, timezone
from enum import Enum
from pydantic import BaseModel, Field


class HealthStatus(str, Enum):
    healthy = "healthy"
    warning = "warning"
    critical = "critical"


class Telemetry(BaseModel):
    device_id: str = Field(min_length=3)
    region: str
    firmware_version: str
    network_type: str
    cpu_usage: float = Field(ge=0, le=100)
    memory_usage: float = Field(ge=0, le=100)
    temperature: float = Field(ge=-20, le=130)
    signal_strength: float = Field(ge=0, le=100)
    packet_loss: float = Field(ge=0, le=100)
    uptime_seconds: int = Field(ge=0)
    reboot_count: int = Field(ge=0)
    buffering_events: int = Field(ge=0)
    channel_switch_ms: int = Field(ge=0)
    app_crash_count: int = Field(ge=0)
    playback_failures: int = Field(ge=0)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Alert(BaseModel):
    id: str
    device_id: str
    region: str
    firmware_version: str
    severity: str
    rule: str
    message: str
    value: float
    threshold: float
    timestamp: datetime


class DeviceLog(BaseModel):
    id: str
    device_id: str
    region: str
    level: str
    event_type: str
    message: str
    timestamp: datetime


class DeviceSnapshot(BaseModel):
    telemetry: Telemetry
    status: HealthStatus
    active_alerts: list[Alert]

