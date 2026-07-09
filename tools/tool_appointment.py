# tools/tool_appointment.py
import pandas as pd
from datetime import datetime, timedelta
import random
import os

# Load real appointment data from your CSV
def load_appointment_data():
    path = "data/processed/appointment_clean.csv"
    if os.path.exists(path):
        return pd.read_csv(path)
    return None

DOCTORS_DB = {
    "cardiology": [
        {"name": "Dr. Priya Sharma",  "hospital": "City Heart Hospital",     "rating": 4.8},
        {"name": "Dr. Amit Verma",    "hospital": "Apollo Medical Centre",   "rating": 4.6},
    ],
    "neurology": [
        {"name": "Dr. Sunita Rao",    "hospital": "Neuro Care Institute",    "rating": 4.9},
        {"name": "Dr. Rahul Mehta",   "hospital": "Brain & Spine Clinic",    "rating": 4.5},
    ],
    "diabetology": [
        {"name": "Dr. Kavita Singh",  "hospital": "Diabetes Care Centre",    "rating": 4.7},
        {"name": "Dr. Arun Patel",    "hospital": "Endocrine Health Clinic", "rating": 4.4},
    ],
    "general": [
        {"name": "Dr. Neha Gupta",    "hospital": "City General Hospital",   "rating": 4.3},
        {"name": "Dr. Vikram Joshi",  "hospital": "Primary Care Clinic",     "rating": 4.5},
    ],
    "orthopedics": [
        {"name": "Dr. Sanjay Kumar",  "hospital": "Bone & Joint Hospital",   "rating": 4.6},
    ],
    "oncology": [
        {"name": "Dr. Meena Reddy",   "hospital": "Cancer Care Centre",      "rating": 4.9},
    ],
}

def generate_slots(days_ahead: int = 7):
    slots = []
    base  = datetime.now()
    times = ["09:00 AM","10:30 AM","12:00 PM","02:00 PM","04:00 PM"]
    for i in range(1, days_ahead + 1):
        date = (base + timedelta(days=i)).strftime("%A, %d %B %Y")
        for t in random.sample(times, k=random.randint(2, 4)):
            slots.append({"date": date, "time": t})
    return slots[:5]

def find_appointment(specialty: str, doctor_name: str = None) -> dict:
    try:
        specialty_lower   = specialty.lower()
        matched_specialty = "general"

        for key in DOCTORS_DB:
            if key in specialty_lower or specialty_lower in key:
                matched_specialty = key
                break

        doctors = DOCTORS_DB[matched_specialty]

        if doctor_name:
            filtered = [d for d in doctors
                        if doctor_name.lower() in d["name"].lower()]
            if filtered:
                doctors = filtered

        # Get real stats from CSV if available
        df        = load_appointment_data()
        stats     = {}
        if df is not None:
            stats = {
                "total_appointments": len(df),
                "no_show_rate":       f"{df['no_show'].mean()*100:.1f}%",
                "busiest_day":        df["appointment_weekday"].mode()[0]
            }

        results = []
        for doctor in doctors:
            results.append({
                "doctor":          doctor["name"],
                "hospital":        doctor["hospital"],
                "specialty":       matched_specialty.title(),
                "rating":          doctor["rating"],
                "available_slots": generate_slots(),
                "booking_note":    "Call hospital to confirm appointment."
            })

        return {
            "specialty":     matched_specialty.title(),
            "doctors_found": len(results),
            "appointments":  results,
            "real_stats":    stats,
            "status":        "success"
        }

    except Exception as e:
        return {"error": str(e), "status": "failed"}


APPOINTMENT_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "find_appointment",
        "description": "Find available doctors and appointment slots by specialty or doctor name",
        "parameters": {
            "type": "object",
            "properties": {
                "specialty": {
                    "type": "string",
                    "description": "Medical specialty e.g. cardiology, neurology, general"
                },
                "doctor_name": {
                    "type": "string",
                    "description": "Optional specific doctor name"
                }
            },
            "required": ["specialty"]
        }
    }
}