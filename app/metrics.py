from prometheus_client import Counter, Gauge, Histogram

telemetry_ingested_total = Counter("stb_telemetry_ingested_total", "Total telemetry events ingested")
alerts_total = Counter("stb_alerts_total", "Total generated alerts", ["severity", "rule", "region", "firmware_version"])

cpu_usage = Gauge("stb_cpu_usage_percent", "STB CPU usage percent", ["device_id", "region", "firmware_version"])
memory_usage = Gauge("stb_memory_usage_percent", "STB memory usage percent", ["device_id", "region", "firmware_version"])
temperature = Gauge("stb_temperature_celsius", "STB temperature in Celsius", ["device_id", "region", "firmware_version"])
signal_strength = Gauge("stb_signal_strength_percent", "STB signal strength percent", ["device_id", "region", "firmware_version"])
packet_loss = Gauge("stb_packet_loss_percent", "STB packet loss percent", ["device_id", "region", "firmware_version"])
reboot_count = Gauge("stb_reboot_count", "STB reboot count", ["device_id", "region", "firmware_version"])
buffering_events = Gauge("stb_buffering_events", "STB buffering event count", ["device_id", "region", "firmware_version"])
app_crash_count = Gauge("stb_app_crash_count", "STB app crash count", ["device_id", "region", "firmware_version"])
playback_failures = Gauge("stb_playback_failures", "STB playback failures", ["device_id", "region", "firmware_version"])
channel_switch = Histogram("stb_channel_switch_seconds", "Channel switch latency", ["region", "firmware_version"])


def record_telemetry(snapshot) -> None:
    telemetry = snapshot.telemetry
    labels = {
        "device_id": telemetry.device_id,
        "region": telemetry.region,
        "firmware_version": telemetry.firmware_version,
    }
    telemetry_ingested_total.inc()
    cpu_usage.labels(**labels).set(telemetry.cpu_usage)
    memory_usage.labels(**labels).set(telemetry.memory_usage)
    temperature.labels(**labels).set(telemetry.temperature)
    signal_strength.labels(**labels).set(telemetry.signal_strength)
    packet_loss.labels(**labels).set(telemetry.packet_loss)
    reboot_count.labels(**labels).set(telemetry.reboot_count)
    buffering_events.labels(**labels).set(telemetry.buffering_events)
    app_crash_count.labels(**labels).set(telemetry.app_crash_count)
    playback_failures.labels(**labels).set(telemetry.playback_failures)
    channel_switch.labels(region=telemetry.region, firmware_version=telemetry.firmware_version).observe(telemetry.channel_switch_ms / 1000)
    for alert in snapshot.active_alerts:
        alerts_total.labels(
            severity=alert.severity,
            rule=alert.rule,
            region=alert.region,
            firmware_version=alert.firmware_version,
        ).inc()

