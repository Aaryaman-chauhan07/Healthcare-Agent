# agents/appointment_agent.py
import os
import json
from groq import Groq
from dotenv import load_dotenv
from tools import TOOL_DISPATCHER

load_dotenv()

class AppointmentAgent:
    """
    Agent 5 — Handles scheduling,
    availability and follow-ups
    """
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model  = "llama-3.1-8b-instant"
        self.name   = "Appointment Agent"

    def run(self, query: str) -> dict:
        print(f"[{self.name}] Processing: {query}")

        # Extract specialty
        specialty = self._extract_specialty(query)
        print(f"[{self.name}] Specialty: {specialty}")

        # Find appointments
        tool_result = TOOL_DISPATCHER["find_appointment"](
            specialty=specialty
        )

        if tool_result["status"] == "failed":
            return {
                "agent":  self.name,
                "query":  query,
                "answer": "Could not find available appointments.",
                "status": "failed"
            }

        # Format appointments
        appt_text = ""
        for appt in tool_result.get("appointments", []):
            appt_text += f"""
Doctor:   {appt['doctor']}
Hospital: {appt['hospital']}
Rating:   {appt['rating']}/5.0
Available Slots:"""
            for slot in appt.get("available_slots", [])[:3]:
                appt_text += f"\n  - {slot['date']} at {slot['time']}"
            appt_text += "\n"

        # Generate response
        prompt = f"""You are a Hospital Appointment Assistant.
Present these available appointments clearly and helpfully.
Include doctor names, hospitals, ratings and available slots.
Add note to call hospital to confirm.

Available Appointments:
{appt_text}

Patient Request: {query}
Response:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 400,
            temperature= 0.3
        )

        return {
            "agent":        self.name,
            "query":        query,
            "answer":       response.choices[0].message.content,
            "specialty":    specialty,
            "appointments": tool_result.get("appointments", []),
            "sources":      [],
            "status":       "success"
        }

    def _extract_specialty(self, query: str) -> str:
        prompt = f"""Extract the medical specialty from this query.
Return ONLY one word specialty name.
Examples: cardiology, neurology, general, orthopedics, oncology

Query: {query}
Specialty:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 10,
            temperature= 0
        )
        return response.choices[0].message.content.strip().lower()