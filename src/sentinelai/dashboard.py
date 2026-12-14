
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="SentinelAI Dashboard",
    page_icon="🛡️",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

# -------------------------------
# FETCH DATA FROM FASTAPI
# -------------------------------

@st.cache_data(ttl=10)
def fetch_data(endpoint):
    response = requests.get(
        f"{API_URL}/{endpoint}",
        timeout=10
    )
    response.raise_for_status()
    return response.json()


try:
    metrics = pd.DataFrame(fetch_data("metrics"))
    logs = pd.DataFrame(fetch_data("logs"))
    anomalies = fetch_data("anomalies")
    incidents = pd.DataFrame(fetch_data("incidents"))
    alerts = pd.DataFrame(fetch_data("alerts"))
    failure_risk = pd.DataFrame(fetch_data("risk"))
    summary = fetch_data("summary")

except requests.exceptions.RequestException as error:
    st.error("Could not connect to the SentinelAI API.")
    st.write("Make sure your FastAPI server is running.")
    st.code("python -m uvicorn sentinelai.api:app --reload")
    st.caption(f"Error: {error}")
    st.stop()


metric_anomalies = pd.DataFrame(
    anomalies.get("metric_anomalies", [])
)

log_anomalies = pd.DataFrame(
    anomalies.get("log_anomalies", [])
)

# -------------------------------
# PAGE HEADER
# -------------------------------

st.title("🛡️ SentinelAI")
st.subheader("Intelligent System Monitoring & Failure Analysis")

st.caption(
    "AI-powered anomaly detection, incident analysis "
    "and automated alert monitoring"
)

if st.sidebar.button("🔄 Refresh Dashboard"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.title("SentinelAI")
st.sidebar.info("Monitoring Dashboard")
st.sidebar.write("Data source: FastAPI + SQLite")
st.sidebar.write("Refresh interval: 10 seconds")


# -------------------------------
# KEY PERFORMANCE INDICATORS
# -------------------------------

st.markdown("## System Overview")

total_incidents = summary.get("total_incidents", 0)
total_alerts = summary.get("total_alerts", 0)

high_incidents = sum(
    1 for item in summary.get("severity_breakdown", [])
    if item.get("severity") == "HIGH"
    for _ in range(item.get("total", 0))
)

medium_incidents = sum(
    1 for item in summary.get("severity_breakdown", [])
    if item.get("severity") == "MEDIUM"
    for _ in range(item.get("total", 0))
)

total_metric_anomalies = (
    int(metric_anomalies["metric_anomaly"].sum())
    if "metric_anomaly" in metric_anomalies.columns else 0
)

total_log_anomalies = (
    int(log_anomalies["log_anomaly"].sum())
    if "log_anomaly" in log_anomalies.columns else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Incidents", total_incidents)
col2.metric("Total Alerts", total_alerts)
col3.metric("HIGH Severity", high_incidents)
col4.metric("MEDIUM Severity", medium_incidents)

st.divider()

# -------------------------------
# SYSTEM METRICS
# -------------------------------



st.markdown("## System Performance")

if not metrics.empty:

    if "timestamp" in metrics.columns:
        metrics["timestamp"] = pd.to_datetime(
            metrics["timestamp"],
            errors="coerce"
        )

        metrics = metrics.dropna(
            subset=["timestamp"]
        ).sort_values("timestamp")

    # Display latest readings
    col1, col2, col3 = st.columns(3)

    metric_details = [
        (col1, "CPU Usage", "cpu_percent"),
        (col2, "Memory Usage", "memory_percent"),
        (col3, "Disk Usage", "disk_percent")
    ]

    for column, title, field in metric_details:

        if field in metrics.columns:
            latest_value = metrics[field].iloc[-1]

            column.metric(
                title,
                f"{latest_value:.2f}%"
            )

    st.markdown("### Individual Performance Trends")

    # Three separate charts
    chart_columns = st.columns(3)

    for chart_column, title, field in [
        (chart_columns[0], "CPU Usage Trend", "cpu_percent"),
        (chart_columns[1], "Memory Usage Trend", "memory_percent"),
        (chart_columns[2], "Disk Usage Trend", "disk_percent")
    ]:

        if field in metrics.columns:

            fig = px.line(
                metrics,
                x="timestamp",
                y=field,
                title=title,
                labels={
                    "timestamp": "Time",
                    field: "Usage (%)"
                }
            )

            fig.update_layout(
                height=350,
                margin=dict(l=15, r=15, t=50, b=15)
            )

            chart_column.plotly_chart(
                fig,
                use_container_width=True
            )

else:
    st.warning("No system metrics available.")

st.divider()

# -------------------------------
# ANOMALY ANALYSIS
# -------------------------------

st.markdown("## Anomaly Detection")

col1, col2 = st.columns(2)

col1.metric(
    "Metric Anomalies",
    total_metric_anomalies
)

col2.metric(
    "Log Anomalies",
    total_log_anomalies
)

if not metric_anomalies.empty and "metric_anomaly" in metric_anomalies.columns:

    metric_counts = metric_anomalies[
        "metric_anomaly"
    ].value_counts().rename(
        index={0: "Normal", 1: "Anomaly"}
    ).reset_index()

    metric_counts.columns = ["Status", "Count"]

    fig = px.pie(
        metric_counts,
        names="Status",
        values="Count",
        title="System Metric Anomaly Distribution",
        hole=0.45
    )

    st.plotly_chart(fig, use_container_width=True)

if not log_anomalies.empty and "log_anomaly" in log_anomalies.columns:

    log_counts = log_anomalies[
        "log_anomaly"
    ].value_counts().rename(
        index={0: "Normal", 1: "Anomaly"}
    ).reset_index()

    log_counts.columns = ["Status", "Count"]

    fig = px.pie(
        log_counts,
        names="Status",
        values="Count",
        title="Application Log Anomaly Distribution",
        hole=0.45
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# -------------------------------
# APPLICATION MONITORING
# -------------------------------

st.markdown("## Application Performance")

if not logs.empty:

    if "timestamp" in logs.columns:
        logs["timestamp"] = pd.to_datetime(
            logs["timestamp"], errors="coerce"
        )

    if "latency_ms" in logs.columns and "timestamp" in logs.columns:

        fig = px.line(
            logs.sort_values("timestamp"),
            x="timestamp",
            y="latency_ms",
            color="service" if "service" in logs.columns else None,
            title="Application Response Latency",
            labels={
                "timestamp": "Time",
                "latency_ms": "Latency (ms)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    if "service" in logs.columns:
        service_counts = logs["service"].value_counts().reset_index()
        service_counts.columns = ["Service", "Log Count"]

        fig = px.bar(
            service_counts,
            x="Service",
            y="Log Count",
            title="Application Logs by Service"
        )

        st.plotly_chart(fig, use_container_width=True)

st.divider()


# -------------------------------
# INCIDENT ANALYSIS
# -------------------------------

st.markdown("## Incident Analysis")

if not incidents.empty:

    # Interactive filters
    col1, col2 = st.columns(2)

    with col1:
        if "service" in incidents.columns:
            services = ["All"] + sorted(
                incidents["service"].dropna().unique().tolist()
            )

            selected_service = st.selectbox(
                "Filter by Service",
                services
            )
        else:
            selected_service = "All"

    with col2:
        if "severity" in incidents.columns:
            severities = ["All"] + sorted(
                incidents["severity"].dropna().unique().tolist()
            )

            selected_severity = st.selectbox(
                "Filter by Severity",
                severities
            )
        else:
            selected_severity = "All"

    # Apply filters
    filtered_incidents = incidents.copy()

    if selected_service != "All":
        filtered_incidents = filtered_incidents[
            filtered_incidents["service"] == selected_service
        ]

    if selected_severity != "All":
        filtered_incidents = filtered_incidents[
            filtered_incidents["severity"] == selected_severity
        ]

    st.metric(
        "Filtered Incidents",
        len(filtered_incidents)
    )

    if not filtered_incidents.empty:

        col1, col2 = st.columns(2)

        # Severity chart
        if "severity" in filtered_incidents.columns:

            severity_counts = (
                filtered_incidents["severity"]
                .value_counts()
                .reset_index()
            )

            severity_counts.columns = [
                "Severity", "Count"
            ]

            fig = px.pie(
                severity_counts,
                names="Severity",
                values="Count",
                title="Incident Severity Distribution",
                hole=0.45,
                color="Severity",
                color_discrete_map={
                    "HIGH": "#EF4444",
                    "MEDIUM": "#F59E0B",
                    "LOW": "#22C55E"
                }
            )

            col1.plotly_chart(
                fig,
                use_container_width=True
            )

        # Service chart
        if "service" in filtered_incidents.columns:

            service_counts = (
                filtered_incidents["service"]
                .value_counts()
                .reset_index()
            )

            service_counts.columns = [
                "Service", "Incidents"
            ]

            fig = px.bar(
                service_counts,
                x="Service",
                y="Incidents",
                title="Incidents by Application Service"
            )

            col2.plotly_chart(
                fig,
                use_container_width=True
            )

        st.markdown("### Filtered Incident Records")

        st.dataframe(
            filtered_incidents,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No incidents match the selected filters.")

else:
    st.info("No incidents available.")

st.divider()


# -------------------------------
# FAILURE RISK ANALYSIS
# -------------------------------

st.markdown("## Failure Risk Analysis")

if not failure_risk.empty:

    # Prepare risk data
    failure_risk["risk_score"] = pd.to_numeric(
        failure_risk["risk_score"],
        errors="coerce"
    )

    if "timestamp" in failure_risk.columns:
        failure_risk["timestamp"] = pd.to_datetime(
            failure_risk["timestamp"],
            errors="coerce"
        )

    # Risk level counts
    risk_counts = failure_risk["risk_level"].value_counts()

    high_risk = int(risk_counts.get("HIGH", 0))
    medium_risk = int(risk_counts.get("MEDIUM", 0))
    low_risk = int(risk_counts.get("LOW", 0))

    average_score = failure_risk["risk_score"].mean()

    # KPI cards
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("HIGH Risk", high_risk)
    col2.metric("MEDIUM Risk", medium_risk)
    col3.metric("LOW Risk", low_risk)
    col4.metric(
        "Average Risk Score",
        f"{average_score:.2f}/100"
    )

    st.divider()

    # Risk distribution
    col1, col2 = st.columns(2)

    with col1:

        risk_distribution = pd.DataFrame({
            "Risk Level": ["HIGH", "MEDIUM", "LOW"],
            "Records": [high_risk, medium_risk, low_risk]
        })

        fig = px.pie(
            risk_distribution,
            names="Risk Level",
            values="Records",
            title="Failure Risk Distribution",
            hole=0.5,
            color="Risk Level",
            color_discrete_map={
                "HIGH": "#EF4444",
                "MEDIUM": "#F59E0B",
                "LOW": "#22C55E"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Risk score trend
    with col2:

        if "timestamp" in failure_risk.columns:

            risk_trend = failure_risk.dropna(
                subset=["timestamp", "risk_score"]
            ).sort_values("timestamp")

            fig = px.line(
                risk_trend,
                x="timestamp",
                y="risk_score",
                title="Failure Risk Score Over Time",
                labels={
                    "timestamp": "Time",
                    "risk_score": "Risk Score"
                }
            )

            fig.update_layout(
                yaxis=dict(range=[0, 100])
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    # Interactive risk filter
    st.markdown("### Failure Risk Records")

    selected_risk = st.selectbox(
        "Filter by Risk Level",
        ["All", "HIGH", "MEDIUM", "LOW"],
        key="failure_risk_filter"
    )

    filtered_risk = failure_risk.copy()

    if selected_risk != "All":
        filtered_risk = filtered_risk[
            filtered_risk["risk_level"] == selected_risk
        ]

    st.metric(
        "Filtered Risk Records",
        len(filtered_risk)
    )

    st.dataframe(
        filtered_risk,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No failure-risk records available.")

st.divider()


# -------------------------------
# ALERT MONITORING
# -------------------------------

st.markdown("## Alert Monitoring")

if not alerts.empty:

    # Alert summary
    high_alerts = alerts[
        alerts["severity"] == "HIGH"
    ]

    medium_alerts = alerts[
        alerts["severity"] == "MEDIUM"
    ]

    col1, col2 = st.columns(2)

    col1.metric(
        "Critical Alerts",
        len(high_alerts)
    )

    col2.metric(
        "Medium Alerts",
        len(medium_alerts)
    )

    st.markdown("### Filter Alerts")

    severity_filter = st.selectbox(
        "Select Alert Severity",
        ["All", "HIGH", "MEDIUM"],
        key="alert_severity_filter"
    )

    filtered_alerts = alerts.copy()

    if severity_filter != "All":
        filtered_alerts = filtered_alerts[
            filtered_alerts["severity"] == severity_filter
        ]

    def highlight_severity(row):

        if row["severity"] == "HIGH":
            return [
                "background-color: #7F1D1D; color: white"
            ] * len(row)

        elif row["severity"] == "MEDIUM":
            return [
                "background-color: #78350F; color: white"
            ] * len(row)

        return [""] * len(row)

    st.dataframe(
        filtered_alerts.style.apply(
            highlight_severity,
            axis=1
        ),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No alerts available.")

st.divider()
