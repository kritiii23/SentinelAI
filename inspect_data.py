
import pandas as pd
import json

metrics = pd.read_csv("data/raw/system_metrics.csv")

print("SYSTEM METRICS")
print(metrics.head())
print("\nShape:", metrics.shape)
print("\nMissing values:")
print(metrics.isnull().sum())
print("\nData types:")
print(metrics.dtypes)

print("\nAPPLICATION LOGS")
with open("data/raw/application_logs.jsonl", "r") as file:
    for i, line in enumerate(file):
        if i == 5:
            break
        print(json.loads(line))
