# data/explore_data.py
import pandas as pd
import os

RAW_PATH = "data/raw"

files = {
    "appointment":   "appointment.csv",
    "patient":       "patient.csv",
    "heart":         "heart.csv",
    "diabetes":      "diabetes.csv",
    "hospital":      "HospInfo.csv",
    "report":        "report.csv",
    "healthcare":    "healthcare_dataset.csv"
}

for name, filename in files.items():
    path = os.path.join(RAW_PATH, filename)
    df   = pd.read_csv(path)
    print(f"\n{'='*50}")
    print(f"FILE: {filename}")
    print(f"Rows: {df.shape[0]} | Columns: {df.shape[1]}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"Missing values:\n{df.isnull().sum()[df.isnull().sum() > 0]}")