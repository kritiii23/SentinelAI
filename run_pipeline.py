
import sys
import subprocess
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PYTHON = sys.executable

def run_stage(name, command):

    print("\n" + "=" * 60)
    print(f"STARTING: {name}")
    print("=" * 60)

    result = subprocess.run(command, cwd=BASE_DIR)

    if result.returncode != 0:
        print(f"\nFAILED: {name}")
        print("Pipeline stopped. Fix the error before continuing.")
        sys.exit(result.returncode)

    print(f"\nCOMPLETED: {name}")


def main():

    parser = argparse.ArgumentParser(
        description="Run the complete SentinelAI pipeline"
    )

    parser.add_argument(
        "--skip-collection",
        action="store_true",
        help="Use existing raw data instead of collecting new data"
    )

    args = parser.parse_args()

    print("\nSENTINELAI - COMPLETE PIPELINE")
    print("Project directory:", BASE_DIR)

    # Step 1: Data collection
    if args.skip_collection:

        raw_metrics = BASE_DIR / "data/raw/system_metrics.csv"
        raw_logs = BASE_DIR / "data/raw/application_logs.jsonl"

        if not raw_metrics.exists() or not raw_logs.exists():
            print("\nERROR: Required raw data files are missing.")
            sys.exit(1)

        print("\nSkipping data collection. Using existing raw data.")

    else:
        run_stage(
            "Synchronized Data Generation",
            [PYTHON, "generate_synchronized_data.py"]
        )

    # Step 2: Preprocessing
    run_stage(
        "Data Preprocessing",
        [PYTHON, "-m", "sentinelai.preprocessing"]
    )

    # Step 3: Anomaly detection
    run_stage(
        "Anomaly Detection",
        [PYTHON, "-m", "sentinelai.anomaly_detector"]
    )

    # Step 4: Model evaluation
    run_stage(
        "Log Anomaly Evaluation",
        [PYTHON, "-m", "sentinelai.evaluate_model"]
    )

    run_stage(
        "Metric Anomaly Evaluation",
        [PYTHON, "-m", "sentinelai.evaluate_metrics"]
    )

    # Step 5: Root cause analysis
    run_stage(
        "Root Cause Analysis",
        [PYTHON, "-m", "sentinelai.root_cause"]
    )

    # Step 6: Alert generation
    run_stage(
        "Alert Generation",
        [PYTHON, "-m", "sentinelai.alert_manager"]
    )

    # Step 7: Failure risk analysis
    run_stage(
        "Failure Risk Analysis",
        [PYTHON, "-m", "sentinelai.failure_predictor"]
    )

    # Step 8: Database update
    run_stage(
        "Database Setup",
        [PYTHON, "-m", "sentinelai.database"]
    )

    # Step 9: Automated testing
    run_stage(
        "Automated Testing",
        [PYTHON, "-m", "pytest", "-v"]
    )

    print("\n" + "=" * 60)
    print("SENTINELAI PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    main()
