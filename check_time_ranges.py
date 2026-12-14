
import pandas as pd

metrics = pd.read_csv(
    "data/processed/metrics_anomalies.csv"
)

logs = pd.read_csv(
    "data/processed/log_anomalies.csv"
)

metrics["timestamp"] = pd.to_datetime(
    metrics["timestamp"], utc=True
)

logs["timestamp"] = pd.to_datetime(
    logs["timestamp"], utc=True
)

print("\nSYSTEM METRICS TIME RANGE")
print("Start:", metrics["timestamp"].min())
print("End:", metrics["timestamp"].max())

print("\nAPPLICATION LOGS TIME RANGE")
print("Start:", logs["timestamp"].min())
print("End:", logs["timestamp"].max())

print("\nTIME OVERLAP")

start = max(
    metrics["timestamp"].min(),
    logs["timestamp"].min()
)

end = min(
    metrics["timestamp"].max(),
    logs["timestamp"].max()
)

if start <= end:
    print("Overlapping period:", start, "to", end)
else:
    print("No overlapping period found.")

