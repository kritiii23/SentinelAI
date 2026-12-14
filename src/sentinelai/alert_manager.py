
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone
import uuid


BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = BASE_DIR / "data/processed/incident_report.csv"
OUTPUT_FILE = BASE_DIR / "data/processed/alerts.csv"


def generate_alerts():

    print("\nStarting Alert Manager...")

    df = pd.read_csv(INPUT_FILE)

    if df.empty:
        print("No incidents found. No alerts generated.")
        return

    alerts = []

    for _, row in df.iterrows():

        severity = row["severity"]
        cause = str(row["probable_cause"])
        service = row["service"]

        if severity == "HIGH":
            message = "Critical system and application anomalies detected."
            action = "Investigate system resources and affected application service immediately."

        elif "High application response latency" in cause:
            message = "Application response latency is unusually high."
            action = "Investigate service performance and database response times."

        elif "Application server error" in cause:
            message = "Application server errors detected."
            action = "Inspect application logs and server error traces."

        elif "High CPU utilization" in cause:
            message = "High CPU utilization detected."
            action = "Identify CPU-intensive processes."

        elif "High memory utilization" in cause:
            message = "High memory utilization detected."
            action = "Inspect memory-intensive processes."

        else:
            message = "Unusual system behaviour detected."
            action = "Investigate system metrics and application logs."

        alerts.append({

            "incident_id": str(uuid.uuid4())[:8],

            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "service": service,

            "severity": severity,

            "alert_message": message,

            "probable_cause": cause,

            "recommended_action": action

        })

    alert_df = pd.DataFrame(alerts)

    alert_df.to_csv(OUTPUT_FILE, index=False)

    print("\nALERT GENERATION COMPLETED")

    print("Total alerts:", len(alert_df))

    print("\nAlert summary:")
    print(alert_df["severity"].value_counts())

    print("\nSample alerts:")
    print(alert_df.head(5).to_string(index=False))

    print("\nSaved to:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_alerts()
