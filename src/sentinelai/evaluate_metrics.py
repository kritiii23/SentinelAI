
import pandas as pd
import numpy as np

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

METRICS_FILE = BASE_DIR / "data/processed/metrics_anomalies.csv"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def evaluate_metric_model():

    print("\nSENTINELAI - SYSTEM METRIC ANOMALY EVALUATION")

    df = pd.read_csv(METRICS_FILE)

    required = [
        "metric_anomaly",
        "metric_anomaly_score",
        "cpu_percent",
        "memory_percent",
        "disk_percent"
    ]

    for column in required:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    total = len(df)
    anomalies = int(df["metric_anomaly"].sum())
    normal = total - anomalies

    anomaly_percentage = (anomalies / total) * 100

    print("\n1. ANOMALY DISTRIBUTION")
    print("----------------------")
    print("Total records:", total)
    print("Normal records:", normal)
    print("Anomalies:", anomalies)
    print(f"Anomaly percentage: {anomaly_percentage:.2f}%")

    anomaly_df = df[df["metric_anomaly"] == 1]

    print("\n2. AVERAGE SYSTEM METRICS")
    print("------------------------")

    columns = ["cpu_percent", "memory_percent", "disk_percent"]

    print("\nNormal records:")
    print(df[df["metric_anomaly"] == 0][columns].mean())

    print("\nAnomalous records:")
    print(anomaly_df[columns].mean())

    print("\n3. ANOMALY SCORE ANALYSIS")
    print("------------------------")
    print("Average anomaly score:",
          round(df["metric_anomaly_score"].mean(), 4))

    print("Average score of anomalies:",
          round(anomaly_df["metric_anomaly_score"].mean(), 4))

    # Save summary
    summary = {
        "total_records": total,
        "normal_records": normal,
        "anomalies": anomalies,
        "anomaly_percentage": round(anomaly_percentage, 2),
        "average_anomaly_score": round(
            df["metric_anomaly_score"].mean(), 4
        )
    }

    pd.DataFrame([summary]).to_csv(
        REPORT_DIR / "metric_evaluation_summary.csv",
        index=False
    )

    # Save comparison
    comparison = df.groupby("metric_anomaly")[columns].mean()

    comparison.index = ["Normal", "Anomaly"]

    comparison.to_csv(
        REPORT_DIR / "metric_behaviour_comparison.csv"
    )

    print("\nEvaluation files saved in reports/")
    print("\nMETRIC EVALUATION COMPLETED")


if __name__ == "__main__":
    evaluate_metric_model()
