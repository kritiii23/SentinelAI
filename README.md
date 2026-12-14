# 🛡️ SentinelAI
### Intelligent System Monitoring, Failure Risk Analysis & Automated Root Cause Detection

SentinelAI is an AI-powered system monitoring platform designed to identify abnormal system behaviour, analyse application logs, correlate anomalies, assess failure risk and generate automated incident alerts.

The project combines machine learning, data analysis, backend APIs and interactive visualisation to provide a unified system monitoring solution.

---

## 1. Problem Statement

Traditional system monitoring tools primarily depend on predefined thresholds and manual log inspection. This can make it difficult to identify unusual behaviour, correlate system-level problems with application errors and investigate potential incidents efficiently.

SentinelAI aims to address these challenges through machine-learning-based anomaly detection, automated event correlation and risk scoring.

## 2. Objectives

- Monitor CPU, memory, disk and network metrics.
- Generate and analyse application logs.
- Detect anomalous behaviour using machine learning.
- Correlate system anomalies with application errors.
- Identify probable root causes using rule-based analysis.
- Calculate failure risk scores.
- Generate severity-based alerts.
- Provide an interactive monitoring dashboard.
- Expose monitoring information through REST APIs.

## 3. Key Features

| Feature | Description |
|---|---|
| System Monitoring | Collects CPU, memory, disk and network metrics. |
| Log Monitoring | Generates and analyses application logs. |
| Anomaly Detection | Uses Isolation Forest to identify unusual behaviour. |
| Root Cause Analysis | Correlates metric and log anomalies. |
| Failure Risk Scoring | Assigns LOW, MEDIUM and HIGH risk levels. |
| Alert Management | Generates alerts with probable causes and recommended actions. |
| REST API | Provides monitoring data through FastAPI. |
| Interactive Dashboard | Visualises system performance, anomalies, incidents and risks. |
| Database | Stores processed information using SQLite. |

## 4. Technology Stack

**Programming Language:** Python 3.11

**Libraries and Frameworks:**
- Pandas
- NumPy
- Scikit-learn
- Psutil
- FastAPI
- Streamlit
- Plotly
- SQLAlchemy
- Joblib
- Pydantic
- Pytest

**Database:** SQLite

**Development Tools:** VS Code, Git and GitHub

## 5. System Architecture

```text
       SYSTEM METRICS
              |
              v
       DATA COLLECTION
              |
              v
       DATA PREPROCESSING
              |
       +------+------+
       |             |
       v             v
   METRIC          LOG
   ANOMALY       ANOMALY
   DETECTION     DETECTION
       |             |
       +------+------+
              |
              v
       ROOT CAUSE ANALYSIS
              |
       +------+------+
       |             |
       v             v
   FAILURE RISK   ALERT
    SCORING     GENERATION
       |             |
       +------+------+
              |
              v
         SQLITE DATABASE
              |
              v
          FASTAPI
              |
              v
      STREAMLIT DASHBOARD
```

## 6. Machine Learning Methodology

### Isolation Forest

SentinelAI uses the Isolation Forest algorithm for unsupervised anomaly detection.

Separate models analyse:
- System performance metrics.
- Application log characteristics.

The algorithm identifies observations that differ significantly from normal patterns.

### Failure Risk Scoring

A rule-based scoring mechanism evaluates multiple indicators:

- Metric anomaly detected: +30
- Log anomaly detected: +30
- HTTP server error: +20
- High application latency: +10
- High CPU utilisation: +5
- High memory utilisation: +5

The final score is capped at 100.

Risk classification:
- LOW: Score below 30
- MEDIUM: Score from 30 to 59
- HIGH: Score of 60 or above

**Note:** This is a heuristic risk assessment mechanism, not a calibrated probability or validated prediction of future failures.

## 7. Project Results

The current demonstration dataset contains 300 synchronized observations.

| Metric | Result |
|---|---:|
| System metric records | 300 |
| Application log records | 300 |
| Metric anomalies | 30 |
| Log anomalies | 30 |
| Incidents identified | 56 |
| HIGH incidents | 4 |
| MEDIUM incidents | 52 |
| Total alerts | 56 |

### Failure Risk Distribution

| Risk Level | Records |
|---|---:|
| LOW | 230 |
| MEDIUM | 38 |
| HIGH | 32 |

Average risk score: **10.6 / 100**

The generated application logs contain synthetic anomaly labels. Reported evaluation results therefore apply to the synthetic demonstration dataset, not independently validated production environments.

## 8. Dashboard Modules

The Streamlit dashboard provides:

1. System Overview
2. System Performance
3. Anomaly Detection
4. Application Performance
5. Incident Analysis
6. Failure Risk Analysis
7. Alert Monitoring

## 9. Installation and Execution

### Prerequisites

- Python 3.11
- Git
- VS Code

### Clone the repository

```bash
git clone https://github.com/kritiii23/SentinelAI.git
cd SentinelAI
```

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
python -m pip install pytest httpx2
```


### Run the complete processing pipeline

Execute the following commands from the project root directory after activating the virtual environment.

**Step 1: Generate synchronized data**
```bash
python generate_synchronized_data.py
```

**Step 2: Preprocess the data**
```bash
python -m sentinelai.preprocessing
```

**Step 3: Detect anomalies**
```bash
python -m sentinelai.anomaly_detector
```

**Step 4: Evaluate anomaly detection models**
```bash
python -m sentinelai.evaluate_model
python -m sentinelai.evaluate_metrics
```

**Step 5: Perform root cause analysis**
```bash
python -m sentinelai.root_cause
```

**Step 6: Generate alerts**
```bash
python -m sentinelai.alert_manager
```

**Step 7: Calculate failure risk**
```bash
python -m sentinelai.failure_predictor
```

**Step 8: Update the database**
```bash
python -m sentinelai.database
```

Ensure each step completes successfully before proceeding to the next.
### Start the FastAPI server

```bash
python -m uvicorn sentinelai.api:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Start the Streamlit dashboard

Open another terminal, activate the virtual environment and run:

```bash
python -m streamlit run src/sentinelai/dashboard.py
```

Dashboard:

http://localhost:8501

### Run automated tests

```bash
python -m pytest tests/test_api.py -v
```

## 10. API Endpoints

| Endpoint | Purpose |
|---|---|
| `/` | API status |
| `/metrics` | System metrics |
| `/logs` | Application logs |
| `/anomalies` | Metric and log anomalies |
| `/incidents` | Incident records |
| `/alerts` | Generated alerts |
| `/summary` | Incident and alert summary |
| `/risk` | Failure risk records |
| `/risk/summary` | Risk distribution and average score |

## 11. Limitations

- The demonstration uses a limited dataset of 300 observations.
- Application logs are synthetically generated.
- Isolation Forest contamination is configured rather than calibrated using production data.
- Root cause analysis uses heuristic correlation and does not establish causation.
- Failure risk scoring evaluates current indicators rather than forecasting future failures.
- Real-world deployment requires larger datasets and independent validation.

## 12. Future Enhancements

- Train predictive models using labelled failure scenarios.
- Explore time-series forecasting and deep learning approaches.
- Improve root cause identification.
- Introduce real-time monitoring and continuous data collection.
- Add advanced alert notifications.
- Improve model evaluation using independent test datasets.
- Deploy the platform in a cloud environment.

## 13. Project Structure

```text
SentinelAI/
├── data/
│   ├── raw/
│   └── processed/
├── models/
├── reports/
│   ├── evaluation_metrics.json
│   ├── confusion_matrix.csv
│   ├── classification_report.csv
│   ├── metric_evaluation_summary.csv
│   └── metric_behaviour_comparison.csv
├── dashboard/
├── tests/
│   ├── test_api.py
│   └── test_ml_outputs.py
├── src/
   └── sentinelai/
      ├── collector.py
      ├── log_generator.py
      ├── preprocessing.py
      ├── anomaly_detector.py
      ├── root_cause.py
      ├── alert_manager.py
      ├── failure_predictor.py
      ├── database.py
      ├── api.py
      └── dashboard.py
        ├── evaluate_model.py
        └── evaluate_metrics.py
├── requirements.txt
├── pyproject.toml
├── .gitignore
└── README.md
├── generate_synchronized_data.py



        
```

## 14. Conclusion

SentinelAI demonstrates the integration of machine learning, system monitoring, automated analysis, backend development and interactive visualisation into a unified platform.

The project explores how anomaly detection and event correlation can support faster identification and investigation of abnormal system behaviour.

---

**Project:** SentinelAI  
**Category:** Advanced Python / Machine Learning / System Monitoring  
**Repository:** https://github.com/kritiii23/SentinelAI