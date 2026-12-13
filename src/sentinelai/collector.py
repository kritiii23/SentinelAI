
import psutil
import pandas as pd
import time

from pathlib import Path
from datetime import datetime, timezone


# Project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Output CSV location
OUTPUT_FILE = BASE_DIR / "data" / "raw" / "system_metrics.csv"


def collect_system_metrics(samples=30, interval=2):

    """
    Collect CPU, memory, disk and network metrics.
    Save the collected data into a CSV file.
    """

    records = []

    print("\nStarting SentinelAI System Monitor...")
    print("---------------------------------------")

    # Initial network counters
    previous_network = psutil.net_io_counters()

    for i in range(samples):

        # CPU utilization
        cpu_usage = psutil.cpu_percent(interval=1)

        # RAM utilization
        memory = psutil.virtual_memory()

        memory_usage = memory.percent
        memory_used = memory.used / (1024 ** 2)

        # Disk utilization
        disk = psutil.disk_usage("/")

        disk_usage = disk.percent

        # Network statistics
        current_network = psutil.net_io_counters()

        sent_mb = (
            current_network.bytes_sent / (1024 ** 2)
        )

        received_mb = (
            current_network.bytes_recv / (1024 ** 2)
        )

        sent_delta_mb = (
            current_network.bytes_sent
            - previous_network.bytes_sent
        ) / (1024 ** 2)

        received_delta_mb = (
            current_network.bytes_recv
            - previous_network.bytes_recv
        ) / (1024 ** 2)

        previous_network = current_network

        # Current timestamp
        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        # Store collected metrics
        record = {
            "timestamp": timestamp,
            "cpu_percent": cpu_usage,
            "memory_percent": memory_usage,
            "memory_used_mb": memory_used,
            "disk_percent": disk_usage,
            "network_sent_mb": sent_mb,
            "network_received_mb": received_mb,
            "network_sent_delta_mb": sent_delta_mb,
            "network_received_delta_mb": received_delta_mb
        }

        records.append(record)

        print(
            f"Sample {i + 1}/{samples} | "
            f"CPU: {cpu_usage}% | "
            f"RAM: {memory_usage}% | "
            f"Disk: {disk_usage}%"
        )

        time.sleep(interval)

    # Convert collected records into DataFrame
    df = pd.DataFrame(records)

    # Ensure output directory exists
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save data
    df.to_csv(OUTPUT_FILE, index=False)

    print("\nCollection completed!")
    print(f"Data saved at: {OUTPUT_FILE}")

    return df


if __name__ == "__main__":

    collect_system_metrics(
        samples=30,
        interval=2
    )
