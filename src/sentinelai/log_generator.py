
import json
import random

from pathlib import Path
from datetime import datetime, timedelta, timezone


BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_FILE = (
    BASE_DIR / "data" / "raw" / "application_logs.jsonl"
)


SERVICES = [
    "authentication",
    "payment",
    "inventory",
    "database",
    "api_gateway"
]


NORMAL_MESSAGES = [
    "Request processed successfully",
    "User authenticated successfully",
    "Database query executed",
    "Inventory updated",
    "API request completed"
]


ERROR_MESSAGES = [
    "Database connection timeout",
    "Payment service unavailable",
    "API request failed",
    "Memory allocation error",
    "Service response timeout"
]


def generate_logs(total_logs=300):

    """
    Generate synthetic application logs.

    Normal logs represent regular application behaviour.
    Anomaly logs simulate service failures.
    """

    records = []

    current_time = datetime.now(timezone.utc)

    for i in range(total_logs):

        service = random.choice(SERVICES)

        # Introduce an abnormal period
        is_anomaly = 120 <= i <= 170

        if is_anomaly:

            level = random.choices(
                ["WARNING", "ERROR"],
                weights=[30, 70]
            )[0]

            message = random.choice(ERROR_MESSAGES)

            latency = random.randint(1200, 3500)

            status_code = random.choice(
                [500, 502, 503, 504]
            )

        else:

            level = random.choices(
                ["INFO", "WARNING"],
                weights=[95, 5]
            )[0]

            message = random.choice(NORMAL_MESSAGES)

            latency = random.randint(50, 400)

            status_code = 200

        timestamp = (
            current_time + timedelta(seconds=i * 2)
        ).isoformat()

        record = {
            "timestamp": timestamp,
            "service": service,
            "level": level,
            "message": message,
            "latency_ms": latency,
            "status_code": status_code,
            "synthetic_anomaly": is_anomaly
        }

        records.append(record)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_FILE, "w") as file:

        for record in records:

            file.write(
                json.dumps(record) + "\n"
            )

    print("Synthetic log generation completed!")

    print(f"Total logs: {len(records)}")

    print(f"Saved at: {OUTPUT_FILE}")


if __name__ == "__main__":

    generate_logs()
