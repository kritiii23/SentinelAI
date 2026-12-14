
import pandas as pd
import numpy as np
import json
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parents[2]

METRICS_FILE = BASE_DIR / "data/raw/system_metrics.csv"
LOGS_FILE = BASE_DIR / "data/raw/application_logs.jsonl"

PROCESSED_DIR = BASE_DIR / "data/processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def preprocess_metrics():

    print("\nProcessing system metrics...")

    df = pd.read_csv(METRICS_FILE)

    # Convert timestamp into datetime
    df["timestamp"] = pd.to_datetime(
        df["timestamp"], utc=True, errors="coerce"
    )

    # Remove duplicate records
    df = df.drop_duplicates()

    # Replace infinite values
    df = df.replace([np.inf, -np.inf], np.nan)

    # Convert numeric columns
    numeric_columns = df.select_dtypes(include="number").columns

    # Handle missing numeric values
    df[numeric_columns] = df[numeric_columns].fillna(
        df[numeric_columns].median()
    )

    # Remove rows with invalid timestamps
    df = df.dropna(subset=["timestamp"])

    # Feature engineering
    df["hour"] = df["timestamp"].dt.hour
    df["minute"] = df["timestamp"].dt.minute

    # Save processed data
    output_file = PROCESSED_DIR / "processed_metrics.csv"
    df.to_csv(output_file, index=False)

    print("System metrics processed successfully!")
    print("Records:", len(df))
    print("Saved to:", output_file)

    return df


def preprocess_logs():

    print("\nProcessing application logs...")

    logs = []

    with open(LOGS_FILE, "r") as file:
        for line in file:
            try:
                logs.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    df = pd.DataFrame(logs)

    # Convert timestamp
    df["timestamp"] = pd.to_datetime(
        df["timestamp"], utc=True, errors="coerce"
    )

    # Remove duplicates
    df = df.drop_duplicates()

    # Handle missing values
    df["latency_ms"] = pd.to_numeric(
        df["latency_ms"], errors="coerce"
    )

    df["status_code"] = pd.to_numeric(
        df["status_code"], errors="coerce"
    )

    df["latency_ms"] = df["latency_ms"].fillna(
        df["latency_ms"].median()
    )

    df = df.dropna(subset=["timestamp", "service", "level"])

    # Feature engineering
    df["hour"] = df["timestamp"].dt.hour
    df["is_error"] = (df["level"] == "ERROR").astype(int)
    df["is_warning"] = (df["level"] == "WARNING").astype(int)
    df["is_server_error"] = (
        df["status_code"].between(500, 599)
    ).astype(int)

    # Preserve synthetic ground-truth label
    df["synthetic_anomaly"] = (
        df["synthetic_anomaly"].fillna(False).astype(bool)
    )

    # Save processed logs
    output_file = PROCESSED_DIR / "processed_logs.csv"
    df.to_csv(output_file, index=False)

    print("Application logs processed successfully!")
    print("Records:", len(df))
    print("Saved to:", output_file)

    return df


if __name__ == "__main__":

    metrics = preprocess_metrics()
    logs = preprocess_logs()

    print("\nPREPROCESSING COMPLETED")
    print("Metrics shape:", metrics.shape)
    print("Logs shape:", logs.shape)
