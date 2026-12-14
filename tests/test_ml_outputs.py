
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"


def test_metric_anomaly_output():
    df = pd.read_csv(DATA_DIR / "metrics_anomalies.csv")

    assert "metric_anomaly" in df.columns
    assert set(df["metric_anomaly"].unique()).issubset({0, 1})
    assert len(df) > 0


def test_log_anomaly_output():
    df = pd.read_csv(DATA_DIR / "log_anomalies.csv")

    assert "log_anomaly" in df.columns
    assert "synthetic_anomaly" in df.columns
    assert set(df["log_anomaly"].unique()).issubset({0, 1})
    assert len(df) > 0


def test_failure_risk_output():
    df = pd.read_csv(DATA_DIR / "failure_risk.csv")

    assert "risk_score" in df.columns
    assert "risk_level" in df.columns

    assert df["risk_score"].between(0, 100).all()

    assert set(df["risk_level"].dropna().unique()).issubset(
        {"LOW", "MEDIUM", "HIGH"}
    )

