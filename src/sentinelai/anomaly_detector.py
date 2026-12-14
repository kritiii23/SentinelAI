
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


BASE_DIR = Path(__file__).resolve().parents[2]

METRICS_FILE = BASE_DIR / "data/processed/processed_metrics.csv"
LOGS_FILE = BASE_DIR / "data/processed/processed_logs.csv"

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def detect_metric_anomalies():

    print("\nDetecting system metric anomalies...")

    df = pd.read_csv(METRICS_FILE)

    features = [
        "cpu_percent",
        "memory_percent",
        "disk_percent",
        "network_sent_delta_mb",
        "network_received_delta_mb"
    ]

    X = df[features].replace([np.inf, -np.inf], np.nan)

    # Fill missing values
    X = X.fillna(X.median())

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Train Isolation Forest
    model = IsolationForest(
        n_estimators=100,
        contamination=0.10,
        random_state=42
    )

    predictions = model.fit_predict(X_scaled)

    # -1 means anomaly, 1 means normal
    df["metric_anomaly"] = (predictions == -1).astype(int)

    df["metric_anomaly_score"] = model.decision_function(
        X_scaled
    )

    # Save model and scaler together
    joblib.dump(
        {"model": model, "scaler": scaler, "features": features},
        MODEL_DIR / "metrics_anomaly_model.joblib"
    )

    output = BASE_DIR / "data/processed/metrics_anomalies.csv"
    df.to_csv(output, index=False)

    print("Metric anomalies detected:", df["metric_anomaly"].sum())

    return df


def detect_log_anomalies():

    print("\nDetecting application log anomalies...")

    df = pd.read_csv(LOGS_FILE)

    features = [
        "latency_ms",
        "status_code",
        "is_error",
        "is_warning",
        "is_server_error"
    ]

    X = df[features].replace([np.inf, -np.inf], np.nan)
    X = X.fillna(X.median())

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = IsolationForest(
        n_estimators=100,
        contamination=0.15,
        random_state=42
    )

    predictions = model.fit_predict(X_scaled)

    df["log_anomaly"] = (predictions == -1).astype(int)

    df["log_anomaly_score"] = model.decision_function(
        X_scaled
    )

    joblib.dump(
        {"model": model, "scaler": scaler, "features": features},
        MODEL_DIR / "logs_anomaly_model.joblib"
    )

    output = BASE_DIR / "data/processed/log_anomalies.csv"
    df.to_csv(output, index=False)

    print("Log anomalies detected:", df["log_anomaly"].sum())

    # Compare against synthetic ground truth for evaluation
    if "synthetic_anomaly" in df.columns:
        from sklearn.metrics import classification_report

        print("\nComparison with synthetic anomaly labels:")
        print(
            classification_report(
                df["synthetic_anomaly"].astype(int),
                df["log_anomaly"],
                zero_division=0
            )
        )

    return df


if __name__ == "__main__":

    metrics = detect_metric_anomalies()
    logs = detect_log_anomalies()

    print("\nANOMALY DETECTION COMPLETED")
