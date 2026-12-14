
from fastapi import FastAPI, HTTPException
import sqlite3
from pathlib import Path
import pandas as pd
import json

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "data" / "sentinelai.db"

app = FastAPI(
    title="SentinelAI API",
    description="Intelligent System Monitoring and Failure Analysis",
    version="1.0.0"
)



def get_data(table_name):
    connection = sqlite3.connect(DB_PATH)

    try:
        df = pd.read_sql_query(
            f'SELECT * FROM "{table_name}"',
            connection
        )

        # Convert NaN and infinity values into JSON null
        return json.loads(
            df.to_json(orient="records", date_format="iso")
        )

    finally:
        connection.close()



@app.get("/")
def home():
    return {
        "message": "Welcome to SentinelAI API",
        "status": "Running"
    }


@app.get("/metrics")
def get_metrics():
    return get_data("system_metrics")


@app.get("/logs")
def get_logs():
    return get_data("application_logs")


@app.get("/anomalies")
def get_anomalies():
    metrics = get_data("metric_anomalies")
    logs = get_data("log_anomalies")

    return {
        "metric_anomalies": metrics,
        "log_anomalies": logs
    }


@app.get("/incidents")
def get_incidents():
    return get_data("incidents")


@app.get("/alerts")
def get_alerts():
    return get_data("alerts")


@app.get("/summary")
def get_summary():

    connection = sqlite3.connect(DB_PATH)

    try:
        incidents = pd.read_sql_query(
            "SELECT severity, COUNT(*) AS total "
            "FROM incidents GROUP BY severity",
            connection
        )

        alerts = pd.read_sql_query(
            "SELECT COUNT(*) AS total FROM alerts",
            connection
        )

        return {
            "total_incidents": int(incidents["total"].sum()),
            "total_alerts": int(alerts["total"].iloc[0]),
            "severity_breakdown": incidents.to_dict(
                orient="records"
            )
        }
    finally:
        connection.close()

@app.get("/risk")
def get_failure_risk():
    return get_data("failure_risk")

@app.get("/risk/summary")
def get_risk_summary():

    connection = sqlite3.connect(DB_PATH)

    try:
        risk_data = pd.read_sql_query(
            """
            SELECT risk_level, COUNT(*) AS total
            FROM failure_risk
            GROUP BY risk_level
            """,
            connection
        )

        average_score = pd.read_sql_query(
            "SELECT AVG(risk_score) AS average_score FROM failure_risk",
            connection
        )

        return {
            "total_records": int(risk_data["total"].sum()),
            "average_risk_score": round(
                float(average_score["average_score"].iloc[0]), 2
            ),
            "risk_distribution": risk_data.to_dict(
                orient="records"
            )
        }

    finally:
        connection.close()
