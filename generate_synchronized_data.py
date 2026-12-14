
import json
import random
import time
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import psutil


BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

METRICS_FILE = RAW_DIR / "system_metrics.csv"
LOGS_FILE = RAW_DIR / "application_logs.jsonl"

SERVICES = [
    "authentication",
    "payment",
    "inventory",
    "database",
    "api_gateway"
]

NORMAL_MESSAGES = [
    "API request completed",
    "Request processed successfully",
    "Database query completed",
    "User authenticated successfully"
]

ANOMALY_MESSAGES = [
    "Database connection timeout",
    "Payment service unavailable",
    "High response latency detected",
    "Internal server error"
]


def generate_data(samples=300, interval=2):

    metrics_data = []
    logs_data = []

    previous_net = psutil.net_io_counters()

    print("Starting synchronized data collection...")

    for i in range(samples):

        timestamp = datetime.now(timezone.utc)

        # Collect system metrics
        cpu = psutil.cpu_percent(interval=None)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")

        current_net = psutil.net_io_counters()

        sent_delta = max(
            0,
            current_net.bytes_sent - previous_net.bytes_sent
        ) / (1024 ** 2)

        received_delta = max(
            0,
            current_net.bytes_recv - previous_net.bytes_recv
        ) / (1024 ** 2)

        previous_net = current_net

        metrics_data.append({
            "timestamp": timestamp.isoformat(),
            "cpu_percent": cpu,
            "memory_percent": memory.percent,
            "memory_used_mb": memory.used / (1024 ** 2),
            "disk_percent": disk.percent,
            "network_sent_delta_mb": sent_delta,
            "network_received_delta_mb": received_delta
        })

        # Generate a log at the same timestamp
        anomaly = random.random() < 0.17

        if anomaly:
            level = random.choice(["WARNING", "ERROR"])
            message = random.choice(ANOMALY_MESSAGES)
            latency = random.randint(1200, 3500)
            status = random.choice([500, 502, 503, 504])
        else:
            level = random.choice(["INFO", "INFO", "WARNING"])
            message = random.choice(NORMAL_MESSAGES)
            latency = random.randint(50, 400)
            status = 200

        logs_data.append({
            "timestamp": timestamp.isoformat(),
            "service": random.choice(SERVICES),
            "level": level,
            "message": message,
            "latency_ms": latency,
            "status_code": status,
            "synthetic_anomaly": anomaly
        })

        if (i + 1) % 50 == 0:
            print(f"Collected {i + 1}/{samples} records")

        time.sleep(interval)

    # Save both datasets
    pd.DataFrame(metrics_data).to_csv(
        METRICS_FILE, index=False
    )

    with open(LOGS_FILE, "w") as file:
        for record in logs_data:
            file.write(json.dumps(record) + "\n")

    print("\nSYNCHRONIZED DATA COLLECTION COMPLETED")
    print("Metrics:", len(metrics_data))
    print("Logs:", len(logs_data))
    print("Files saved successfully.")


if __name__ == "__main__":
    generate_data(samples=300, interval=2)
