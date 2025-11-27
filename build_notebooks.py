"""Utility script to (re)build notebooks for the forecasting project.

This version is intentionally lightweight: it simply ensures that the main
dataset and pipeline module are available and prints a short status report.
"""
from pathlib import Path


def main():
    root = Path(".")
    data_file = root / "dataset_pcs.csv"
    pipeline_file = root / "three_phase_linear.py"

    print("Checking project structure...")
    print(f"- dataset_pcs.csv exists: {data_file.exists()}")
    print(f"- three_phase_linear.py exists: {pipeline_file.exists()}")

    if not data_file.exists():
        raise SystemExit("dataset_pcs.csv is missing – place it in the project root.")
    if not pipeline_file.exists():
        raise SystemExit("three_phase_linear.py is missing – place it in the project root.")

    print("Project structure looks OK. You can open the notebook and run the cells.")


if __name__ == "__main__":
    main()
