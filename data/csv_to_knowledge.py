# data/csv_to_knowledge.py
import pandas as pd
import os

PROC = "data/processed"
KB   = "knowledge_base"

# ── 1. DIABETES → diseases/diabetes_cases.txt ────────────────────
print("Converting diabetes data...")
df = pd.read_csv(f"{PROC}/diabetes_clean.csv")

lines = ["DISEASE: Type 2 Diabetes — Patient Data Analysis\nCATEGORY: Endocrine Disease\n"]
diabetic     = df[df["Outcome"] == 1]
non_diabetic = df[df["Outcome"] == 0]

lines.append(f"DATASET SUMMARY:")
lines.append(f"Total patients analyzed: {len(df)}")
lines.append(f"Diabetic patients: {len(diabetic)} ({len(diabetic)/len(df)*100:.1f}%)")
lines.append(f"Non-diabetic patients: {len(non_diabetic)} ({len(non_diabetic)/len(df)*100:.1f}%)")
lines.append(f"\nKEY CLINICAL STATISTICS:")
lines.append(f"Average Glucose (Diabetic):     {diabetic['Glucose'].mean():.1f} mg/dL")
lines.append(f"Average Glucose (Non-Diabetic): {non_diabetic['Glucose'].mean():.1f} mg/dL")
lines.append(f"Average BMI (Diabetic):         {diabetic['BMI'].mean():.1f}")
lines.append(f"Average BMI (Non-Diabetic):     {non_diabetic['BMI'].mean():.1f}")
lines.append(f"Average Age (Diabetic):         {diabetic['Age'].mean():.1f} years")
lines.append(f"Average Blood Pressure:         {df['BloodPressure'].mean():.1f} mmHg")
lines.append(f"\nBMI DISTRIBUTION:")
for cat, count in df["BMI_Category"].value_counts().items():
    lines.append(f"  {cat}: {count} patients ({count/len(df)*100:.1f}%)")

lines.append(f"\nGLUCOSE RISK DISTRIBUTION:")
for risk, count in df["Glucose_Risk"].value_counts().items():
    lines.append(f"  {risk}: {count} patients")

with open(f"{KB}/diseases/diabetes_data.txt", "w") as f:
    f.write("\n".join(lines))
print("  Saved: diabetes_data.txt")

# ── 2. HEART → diseases/heart_disease.txt ───────────────────────
print("Converting heart disease data...")
df = pd.read_csv(f"{PROC}/heart_clean.csv")

lines = ["DISEASE: Heart Disease — Patient Data Analysis\nCATEGORY: Cardiovascular Disease\n"]
hd     = df[df["target"] == 1]
no_hd  = df[df["target"] == 0]

lines.append(f"DATASET SUMMARY:")
lines.append(f"Total patients: {len(df)}")
lines.append(f"With heart disease: {len(hd)} ({len(hd)/len(df)*100:.1f}%)")
lines.append(f"Without heart disease: {len(no_hd)} ({len(no_hd)/len(df)*100:.1f}%)")
lines.append(f"\nKEY CLINICAL INDICATORS:")
lines.append(f"Average Age: {df['age'].mean():.1f} years")
lines.append(f"Average Resting BP: {df['trestbps'].mean():.1f} mmHg")
lines.append(f"Average Cholesterol: {df['chol'].mean():.1f} mg/dL")
lines.append(f"Average Max Heart Rate: {df['thalach'].mean():.1f} bpm")
lines.append(f"\nCHEST PAIN TYPE DISTRIBUTION:")
for label, count in df["cp_label"].value_counts().items():
    lines.append(f"  {label}: {count} patients")
lines.append(f"\nGENDER DISTRIBUTION:")
for label, count in df["sex_label"].value_counts().items():
    lines.append(f"  {label}: {count} patients")

with open(f"{KB}/diseases/heart_disease_data.txt", "w") as f:
    f.write("\n".join(lines))
print("  Saved: heart_disease_data.txt")

# ── 3. HEALTHCARE DATASET → diseases + drugs ─────────────────────
print("Converting healthcare dataset...")
df = pd.read_csv(f"{PROC}/healthcare_clean.csv")

# Group by medical condition
for condition, group in df.groupby("medical_condition"):
    safe_name = condition.lower().replace(" ", "_").replace("/", "_")
    lines = [f"DISEASE: {condition}\nCATEGORY: Healthcare Dataset\n"]
    lines.append(f"Total patients with {condition}: {len(group)}")
    lines.append(f"Average Age: {group['age'].mean():.1f} years")
    lines.append(f"Gender split: {group['gender'].value_counts().to_dict()}")
    lines.append(f"Common medications: {group['medication'].value_counts().head(3).index.tolist()}")
    lines.append(f"Admission types: {group['admission_type'].value_counts().to_dict()}")
    lines.append(f"Average billing: ${group['billing_amount'].mean():.2f}")
    lines.append(f"Test results: {group['test_results'].value_counts().to_dict()}")

    with open(f"{KB}/diseases/{safe_name}_data.txt", "w") as f:
        f.write("\n".join(lines))

print(f"  Saved: {df['medical_condition'].nunique()} condition files")

# ── 4. HOSPITAL INFO → hospital_faqs ────────────────────────────
print("Converting hospital info...")
df = pd.read_csv(f"{PROC}/hospital_clean.csv")

lines = ["HOSPITAL INFORMATION DATABASE\nCATEGORY: Hospital FAQs\n"]
lines.append(f"Total hospitals in database: {len(df)}")
lines.append(f"\nHOSPITAL TYPES AVAILABLE:")
for htype, count in df["hospital_type"].value_counts().items():
    lines.append(f"  {htype}: {count} hospitals")
lines.append(f"\nHOSPITALS WITH EMERGENCY SERVICES:")
emerg = df[df["emergency_services"] == "Yes"]
lines.append(f"  {len(emerg)} out of {len(df)} hospitals ({len(emerg)/len(df)*100:.1f}%)")
lines.append(f"\nTOP RATED HOSPITALS (Rating 5):")
top = df[df["overall_rating"] == "5"][["hospital_name", "city", "state"]].head(10)
for _, row in top.iterrows():
    lines.append(f"  {row['hospital_name']} — {row['city']}, {row['state']}")

with open(f"{KB}/hospital_faqs/hospital_directory.txt", "w") as f:
    f.write("\n".join(lines))
print("  Saved: hospital_directory.txt")

# ── 5. REPORT → patient_education ────────────────────────────────
print("Converting medical reports...")
df = pd.read_csv(f"{PROC}/report_clean.csv")

for specialty, group in df.groupby("medical_specialty"):
    safe = specialty.lower().replace(" ", "_").replace("/", "_")[:40]
    lines = [f"MEDICAL SPECIALTY: {specialty}\nCATEGORY: Clinical Reports\n"]
    lines.append(f"Number of reports: {len(group)}")
    lines.append(f"\nSAMPLE REPORT DESCRIPTIONS:")
    for _, row in group.head(3).iterrows():
        lines.append(f"\n- {row.get('description','N/A')}")
        if pd.notna(row.get("keywords")):
            lines.append(f"  Keywords: {row['keywords'][:200]}")

    with open(f"{KB}/patient_education/{safe}_reports.txt", "w") as f:
        f.write("\n".join(lines))

print(f"  Saved: {df['medical_specialty'].nunique()} specialty files")

# ── 6. APPOINTMENT → guidelines ──────────────────────────────────
print("Converting appointment data...")
df = pd.read_csv(f"{PROC}/appointment_clean.csv")

lines = ["APPOINTMENT SCHEDULING GUIDELINES\nCATEGORY: Hospital Operations\n"]
lines.append(f"Total appointments analyzed: {len(df)}")
no_show_rate = df["no_show"].mean() * 100 if df["no_show"].dtype != object else 0
lines.append(f"Overall no-show rate: {no_show_rate:.1f}%")
lines.append(f"\nAPPOINTMENT BY WEEKDAY:")
for day, count in df["appointment_weekday"].value_counts().items():
    lines.append(f"  {day}: {count} appointments")
lines.append(f"\nPATIENT AGE GROUPS:")
df["age_group"] = pd.cut(df["age"], bins=[0,18,40,60,120],
                          labels=["Child(0-18)","Adult(19-40)","Middle-aged(41-60)","Senior(61+)"])
for grp, count in df["age_group"].value_counts().items():
    lines.append(f"  {grp}: {count} patients")
lines.append(f"\nCONDITION PREVALENCE IN APPOINTMENT DATA:")
lines.append(f"  Hypertension: {df['hypertension'].sum()} patients ({df['hypertension'].mean()*100:.1f}%)")
lines.append(f"  Diabetes: {df['diabetes'].sum()} patients ({df['diabetes'].mean()*100:.1f}%)")
lines.append(f"  Alcoholism: {df['alcoholism'].sum()} patients ({df['alcoholism'].mean()*100:.1f}%)")

with open(f"{KB}/guidelines/appointment_patterns.txt", "w") as f:
    f.write("\n".join(lines))
print("  Saved: appointment_patterns.txt")

print("\nAll CSVs converted to knowledge base!")
print("\nFiles created:")
for folder in ["diseases", "drugs", "guidelines", "hospital_faqs", "patient_education"]:
    files = os.listdir(f"{KB}/{folder}")
    print(f"  knowledge_base/{folder}/: {len(files)} files")