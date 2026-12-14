
from fastapi.testclient import TestClient
from sentinelai.api import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "Running"


def test_metrics():
    response = client.get("/metrics")
    assert response.status_code == 200


def test_logs():
    response = client.get("/logs")
    assert response.status_code == 200


def test_anomalies():
    response = client.get("/anomalies")
    assert response.status_code == 200


def test_incidents():
    response = client.get("/incidents")
    assert response.status_code == 200


def test_alerts():
    response = client.get("/alerts")
    assert response.status_code == 200


def test_failure_risk():
    response = client.get("/risk")
    assert response.status_code == 200


def test_failure_risk_summary():
    response = client.get("/risk/summary")
    assert response.status_code == 200

    data = response.json()

    assert data["total_records"] == 300
    assert isinstance(data["average_risk_score"], (int, float))
    assert 0 <= data["average_risk_score"] <= 100
