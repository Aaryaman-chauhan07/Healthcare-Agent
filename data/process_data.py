# data/process_data.py
import pandas as pd
import os

RAW  = "data/raw"
PROC = "data/processed"
os.makedirs(PROC, exist_ok=True)

# ── 1. DIABETES CSV ───────────────────────────────────────────────
print("Processing diabetes.csv...")
df = pd.read_csv(f"{RAW}/diabetes.csv")

# Add readable labels
df["Outcome_Label"] = df["Outcome"].map({1: "Diabetic", 0: "Non-Diabetic"})

# Add risk level based on glucose
def glucose_risk(g):
    if g >= 126:   return "High (Diabetic Range)"
    elif g >= 100: return "Medium (Pre-Diabetic)"
    else:          return "Normal"

df["Glucose_Risk"] = df["Glucose"].apply(glucose_risk)

# Add BMI category
def bmi_cat(b):
    if b < 18.5:   return "Underweight"
    elif b < 25:   return "Normal"
    elif b < 30:   return "Overweight"
    else:          return "Obese"

df["BMI_Category"] = df["BMI"].apply(bmi_cat)
df.to_csv(f"{PROC}/diabetes_clean.csv", index=False)
print(f"  Saved: {len(df)} rows")

# ── 2. HEART CSV ─────────────────────────────────────────────────
print("Processing heart.csv...")
df = pd.read_csv(f"{RAW}/heart.csv")

# Decode encoded columns into readable labels
df["sex_label"]  = df["sex"].map({1: "Male", 0: "Female"})
df["cp_label"]   = df["cp"].map({
    0: "Typical Angina",
    1: "Atypical Angina",
    2: "Non-Anginal Pain",
    3: "Asymptomatic"
})
df["target_label"] = df["target"].map({1: "Heart Disease", 0: "No Heart Disease"})
df["fbs_label"]    = df["fbs"].map({1: "Fasting BS > 120 mg/dl", 0: "Fasting BS <= 120 mg/dl"})

df.to_csv(f"{PROC}/heart_clean.csv", index=False)
print(f"  Saved: {len(df)} rows")

# ── 3. APPOINTMENT CSV ───────────────────────────────────────────
print("Processing appointment.csv...")
df = pd.read_csv(f"{RAW}/appointment.csv")

# Keep only useful columns
df = df[[
    "patientid", "gender", "age", "neighbourhood",
    "hypertension", "diabetes", "alcoholism",
    "no_show", "lead_time_days",
    "appointment_weekday", "scheduled_weekday"
]]

# Clean no_show column
df["no_show"] = df["no_show"].map({"Yes": 1, "No": 0}) if df["no_show"].dtype == object else df["no_show"]
df["age"]     = df["age"].clip(lower=0, upper=120)  # remove invalid ages
df            = df.dropna()

df.to_csv(f"{PROC}/appointment_clean.csv", index=False)
print(f"  Saved: {len(df)} rows")

# ── 4. PATIENT CSV ───────────────────────────────────────────────
print("Processing patient.csv...")
df = pd.read_csv(f"{RAW}/patient.csv")
df = df.drop(columns=["Unnamed: 0"], errors="ignore")
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
df = df.dropna(subset=["patient_id", "age", "gender"])

df.to_csv(f"{PROC}/patient_clean.csv", index=False)
print(f"  Saved: {len(df)} rows")

# ── 5. HOSPITAL INFO CSV ─────────────────────────────────────────
print("Processing HospInfo.csv...")
df = pd.read_csv(f"{RAW}/HospInfo.csv")

# Keep key columns
df = df[[
    "Provider ID", "Hospital Name", "City", "State",
    "Phone Number", "Hospital Type", "Hospital Ownership",
    "Emergency Services", "Hospital overall rating"
]]
df.columns = [
    "provider_id", "hospital_name", "city", "state",
    "phone", "hospital_type", "ownership",
    "emergency_services", "overall_rating"
]
df = df.dropna(subset=["hospital_name"])
df.to_csv(f"{PROC}/hospital_clean.csv", index=False)
print(f"  Saved: {len(df)} rows")

# ── 6. REPORT CSV ────────────────────────────────────────────────
print("Processing report.csv...")
df = pd.read_csv(f"{RAW}/report.csv")
df = df.drop(columns=["Unnamed: 0"], errors="ignore")
df = df.dropna(subset=["transcription"])
df = df[df["transcription"].str.len() > 50]  # remove very short entries

df.to_csv(f"{PROC}/report_clean.csv", index=False)
print(f"  Saved: {len(df)} rows")

# ── 7. HEALTHCARE DATASET CSV ────────────────────────────────────
print("Processing healthcare_dataset.csv...")
df = pd.read_csv(f"{RAW}/healthcare_dataset.csv")
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
df = df.dropna()

df.to_csv(f"{PROC}/healthcare_clean.csv", index=False)
print(f"  Saved: {len(df)} rows")

print("\nAll files processed and saved to data/processed/")