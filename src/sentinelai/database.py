
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "sentinelai.db"


def create_database():

    print("Starting Database Setup...")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    files = {
        "system_metrics": "processed_metrics.csv",
        "application_logs": "processed_logs.csv",
        "metric_anomalies": "metrics_anomalies.csv",
        "log_anomalies": "log_anomalies.csv",
        "correlated_events": "correlated_events.csv",
        "incidents": "incident_report.csv",
        "alerts": "alerts.csv",
        "failure_risk": "failure_risk.csv"
    }

    for table_name, file_name in files.items():

        file_path = DATA_DIR / file_name

        if file_path.exists():

            df = pd.read_csv(file_path)

            df.to_sql(
                table_name,
                connection,
                if_exists="replace",
                index=False
            )

            print(f"{table_name}: {len(df)} records inserted")

        else:
            print(f"Skipping {file_name}: File not found")

    connection.close()

    print("\nDATABASE SETUP COMPLETED")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    create_database()
