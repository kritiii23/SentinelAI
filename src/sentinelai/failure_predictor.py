
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "processed"

METRICS_FILE = DATA_DIR / "metrics_anomalies.csv"
LOGS_FILE = DATA_DIR / "log_anomalies.csv"


def calculate_failure_risk():

    print("Starting Failure Risk Analysis...")

    metrics = pd.read_csv(METRICS_FILE)
    logs = pd.read_csv(LOGS_FILE)

    metrics["timestamp"] = pd.to_datetime(
        metrics["timestamp"], utc=True
    )

    logs["timestamp"] = pd.to_datetime(
        logs["timestamp"], utc=True
    )

    # Match system metrics with application logs
    data = pd.merge(
        metrics,
        logs,
        on="timestamp",
        how="inner",
        validate="one_to_one",
        suffixes=("_metric", "_log")
    )

    print("Matched records:", len(data))

    # Convert required fields to numeric values
    numeric_columns = [
        "cpu_percent",
        "memory_percent",
        "disk_percent",
        "latency_ms",
        "status_code",
        "metric_anomaly",
        "log_anomaly"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column], errors="coerce"
            ).fillna(0)

    # Initialize risk score
    data["risk_score"] = 0
    data["risk_reasons"] = ""

    # Metric anomaly contribution
    if "metric_anomaly" in data.columns:
        data["risk_score"] += (
            data["metric_anomaly"] == 1
        ).astype(int) * 30

    # Log anomaly contribution
    if "log_anomaly" in data.columns:
        data["risk_score"] += (
            data["log_anomaly"] == 1
        ).astype(int) * 30

    # Server error contribution
    if "status_code" in data.columns:
        data["risk_score"] += (
            data["status_code"] >= 500
        ).astype(int) * 20

    # High latency contribution
    if "latency_ms" in data.columns:
        data["risk_score"] += (
            data["latency_ms"] >= 1000
        ).astype(int) * 10

    # High CPU contribution
    if "cpu_percent" in data.columns:
        data["risk_score"] += (
            data["cpu_percent"] >= 80
        ).astype(int) * 5

    # High memory contribution
    if "memory_percent" in data.columns:
        data["risk_score"] += (
            data["memory_percent"] >= 85
        ).astype(int) * 5

    data["risk_score"] = data["risk_score"].clip(0, 100)

    # Assign risk category
    data["risk_level"] = data["risk_score"].apply(
        lambda score:
            "HIGH" if score >= 60
            else "MEDIUM" if score >= 30
            else "LOW"
    )

    # Explain the risk score
    for index, row in data.iterrows():

        reasons = []

        if row.get("metric_anomaly", 0) == 1:
            reasons.append("System metric anomaly")

        if row.get("log_anomaly", 0) == 1:
            reasons.append("Application log anomaly")

        if row.get("status_code", 0) >= 500:
            reasons.append("Server error")

        if row.get("latency_ms", 0) >= 1000:
            reasons.append("High application latency")

        if row.get("cpu_percent", 0) >= 80:
            reasons.append("High CPU usage")

        if row.get("memory_percent", 0) >= 85:
            reasons.append("High memory usage")

        data.at[index, "risk_reasons"] = (
            "; ".join(reasons)
            if reasons else "No major risk indicators"
        )

    # Save results
    output_file = DATA_DIR / "failure_risk.csv"

    data.to_csv(output_file, index=False)

    print("\nFAILURE RISK ANALYSIS COMPLETED")

    print("\nRisk distribution:")
    print(data["risk_level"].value_counts())

    print("\nAverage risk score:")
    print(round(data["risk_score"].mean(), 2))

    print("\nSample results:")
    print(
        data[
            ["timestamp", "risk_score", "risk_level", "risk_reasons"]
        ].head(10).to_string(index=False)
    )

    print("\nSaved to:", output_file)


if __name__ == "__main__":
    calculate_failure_risk()
