
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

METRICS_FILE = BASE_DIR / "data/processed/metrics_anomalies.csv"
LOGS_FILE = BASE_DIR / "data/processed/log_anomalies.csv"

OUTPUT_DIR = BASE_DIR / "data/processed"


def correlate_anomalies():

    print("\nStarting Root Cause Analysis...")

    metrics = pd.read_csv(METRICS_FILE)
    logs = pd.read_csv(LOGS_FILE)

    # Convert timestamps
    metrics["timestamp"] = pd.to_datetime(
        metrics["timestamp"], utc=True
    )

    logs["timestamp"] = pd.to_datetime(
        logs["timestamp"], utc=True
    )

    # Match records having the same timestamp
    combined = pd.merge(
        metrics,
        logs,
        on="timestamp",
        how="inner",
        suffixes=("_metric", "_log"),
        validate="one_to_one"
    )

    print("Matched records:", len(combined))

    incidents = []

    for _, row in combined.iterrows():

        metric_anomaly = int(row["metric_anomaly"])
        log_anomaly = int(row["log_anomaly"])

        # Ignore completely normal records
        if metric_anomaly == 0 and log_anomaly == 0:
            continue

        cpu = row["cpu_percent"]
        memory = row["memory_percent"]
        latency = row["latency_ms"]
        status = row["status_code"]

        message = str(row["message"])
        service = str(row["service"])

        causes = []

        if metric_anomaly == 1:
            if cpu >= 80:
                causes.append("High CPU utilization")

            if memory >= 85:
                causes.append("High memory utilization")

            if row["disk_percent"] >= 90:
                causes.append("High disk utilization")

            if not causes:
                causes.append("Unusual system resource behaviour")

        if log_anomaly == 1:
            if status >= 500:
                causes.append("Application server error")

            if latency >= 1000:
                causes.append("High application response latency")

            if "timeout" in message.lower():
                causes.append("Possible service or database timeout")

        if metric_anomaly == 1 and log_anomaly == 1:
            severity = "HIGH"
        elif log_anomaly == 1:
            severity = "MEDIUM"
        else:
            severity = "MEDIUM"

        if metric_anomaly == 1 and log_anomaly == 1:
            correlation = "System and application anomalies coincide"
        elif metric_anomaly == 1:
            correlation = "System metric anomaly only"
        else:
            correlation = "Application log anomaly only"

        incidents.append({
            "timestamp": row["timestamp"],
            "service": service,
            "severity": severity,
            "metric_anomaly": metric_anomaly,
            "log_anomaly": log_anomaly,
            "cpu_percent": cpu,
            "memory_percent": memory,
            "latency_ms": latency,
            "status_code": status,
            "message": message,
            "correlation": correlation,
            "probable_cause": "; ".join(sorted(set(causes)))
        })

    # Create incident report
    report = pd.DataFrame(incidents)

    output_file = OUTPUT_DIR / "incident_report.csv"

    report.to_csv(output_file, index=False)

    # Save complete matched dataset too
    combined.to_csv(
        OUTPUT_DIR / "correlated_events.csv",
        index=False
    )

    print("\nROOT CAUSE ANALYSIS COMPLETED")

    print("Matched records:", len(combined))
    print("Incidents identified:", len(report))

    if not report.empty:

        print("\nSeverity summary:")
        print(report["severity"].value_counts())

        print("\nSample incidents:")
        print(
            report[
                [
                    "timestamp",
                    "service",
                    "severity",
                    "probable_cause"
                ]
            ].head(10).to_string(index=False)
        )

    print("\nIncident report saved to:", output_file)


if __name__ == "__main__":
    correlate_anomalies()
