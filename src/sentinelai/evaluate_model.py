
import pandas as pd
import json

from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

BASE_DIR = Path(__file__).resolve().parents[2]

LOGS_FILE = BASE_DIR / "data/processed/log_anomalies.csv"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def evaluate_log_model():

    print("\nSENTINELAI - LOG ANOMALY MODEL EVALUATION")

    df = pd.read_csv(LOGS_FILE)

    required_columns = ["synthetic_anomaly", "log_anomaly"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    actual = df["synthetic_anomaly"].astype(int)
    predicted = df["log_anomaly"].astype(int)

    accuracy = accuracy_score(actual, predicted)
    precision = precision_score(actual, predicted, zero_division=0)
    recall = recall_score(actual, predicted, zero_division=0)
    f1 = f1_score(actual, predicted, zero_division=0)

    cm = confusion_matrix(actual, predicted, labels=[0, 1])

    report = classification_report(
        actual,
        predicted,
        labels=[0, 1],
        target_names=["Normal", "Anomaly"],
        zero_division=0,
        output_dict=True
    )

    print("\nPERFORMANCE METRICS")
    print("-------------------")
    print(f"Accuracy  : {accuracy:.4f}")
    print(f"Precision : {precision:.4f}")
    print(f"Recall    : {recall:.4f}")
    print(f"F1 Score  : {f1:.4f}")

    print("\nCONFUSION MATRIX")
    print("----------------")
    print(cm)

    print("\nCLASSIFICATION REPORT")
    print("---------------------")
    print(classification_report(
        actual,
        predicted,
        labels=[0, 1],
        target_names=["Normal", "Anomaly"],
        zero_division=0
    ))

    # Save metrics
    metrics = {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1
    }

    with open(REPORT_DIR / "evaluation_metrics.json", "w") as file:
        json.dump(metrics, file, indent=4)

    # Save confusion matrix
    cm_df = pd.DataFrame(
        cm,
        index=["Actual Normal", "Actual Anomaly"],
        columns=["Predicted Normal", "Predicted Anomaly"]
    )

    cm_df.to_csv(REPORT_DIR / "confusion_matrix.csv")

    # Save classification report
    pd.DataFrame(report).transpose().to_csv(
        REPORT_DIR / "classification_report.csv"
    )

    print("\nEvaluation files saved in reports/")

    print("\nEVALUATION COMPLETED")


if __name__ == "__main__":
    evaluate_log_model()

