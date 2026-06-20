import asyncio
import os
import random
from datetime import datetime, timezone

import httpx

API_URL = os.getenv("API_URL", "http://localhost:8000/api/telemetry")
REGIONS = ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Hyderabad", "Kolkata"]
FIRMWARE = ["v5.1.9", "v5.2.0", "v5.2.1", "v6.0.0-beta"]
NETWORKS = ["fiber", "dsl", "cable", "wifi"]


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def make_payload(index: int) -> dict:
    region = REGIONS[index % len(REGIONS)]
    firmware = random.choices(FIRMWARE, weights=[25, 35, 30, 10])[0]
    degraded = random.random() < 0.14 or firmware == "v6.0.0-beta" and random.random() < 0.24
    weak_signal = degraded and random.random() < 0.55
    hot = degraded and random.random() < 0.28
    crashes = random.randint(1, 5) if degraded and random.random() < 0.22 else 0
    reboots = random.randint(2, 7) if degraded and random.random() < 0.22 else random.randint(0, 1)

    return {
        "device_id": f"stb-{region.lower()}-{index:04d}",
        "region": region,
        "firmware_version": firmware,
        "network_type": random.choice(NETWORKS),
        "cpu_usage": round(clamp(random.gauss(48 if not degraded else 72, 15), 5, 99), 2),
        "memory_usage": round(clamp(random.gauss(58 if not degraded else 79, 13), 10, 99), 2),
        "temperature": round(clamp(random.gauss(58 if not hot else 86, 8), 25, 105), 2),
        "signal_strength": round(clamp(random.gauss(76 if not weak_signal else 34, 12), 5, 100), 2),
        "packet_loss": round(clamp(random.expovariate(1.3) if not degraded else random.uniform(4, 14), 0, 35), 2),
        "uptime_seconds": random.randint(600, 900000),
        "reboot_count": reboots,
        "buffering_events": random.randint(0, 2) if not degraded else random.randint(3, 12),
        "channel_switch_ms": random.randint(380, 1400) if not degraded else random.randint(1800, 5200),
        "app_crash_count": crashes,
        "playback_failures": random.randint(0, 1) if not degraded else random.randint(1, 5),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


async def main() -> None:
    async with httpx.AsyncClient(timeout=5) as client:
        while True:
            payloads = [make_payload(index) for index in range(1, 121)]
            await asyncio.gather(*(client.post(API_URL, json=payload) for payload in payloads), return_exceptions=True)
            print(f"sent {len(payloads)} telemetry events")
            await asyncio.sleep(3)


if __name__ == "__main__":
    asyncio.run(main())
