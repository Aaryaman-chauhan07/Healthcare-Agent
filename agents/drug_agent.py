# agents/drug_agent.py
import os
import json
from groq import Groq
from dotenv import load_dotenv
from tools import TOOL_DISPATCHER


load_dotenv()

class DrugInformationAgent:
    """
    Agent 2 — Handles medication info,
    side effects and safety warnings, with source citations
    """
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model  = "llama-3.1-8b-instant"
        self.name   = "Drug Information Agent"

    def run(self, query: str) -> dict:
        print(f"[{self.name}] Processing: {query}")
        medicine_words = [
    "medicine",
    "medicines",
    "medication",
    "drug",
    "drugs",
    "tablet",
    "tablets",
    "pill",
    "capsule",
    "capsules",
    "used for",
    "treat",
    "treatment",
    "what should i take",
    "what medicine",
    "which medicine",
    "which medicines",
    "common medicine",
    "recommended medicine",
    "recommended medicines",
    "first line"
]

        if any(word in query.lower() for word in medicine_words):

            treatment = TOOL_DISPATCHER["get_common_medicines"](query)
            print("Treatment:", treatment)

            if treatment["status"] == "success":

                meds = ", ".join(treatment["medicines"])

                prompt = f"""
        The patient asked:

        {query}

        Common medicines include:

        {meds}

        Explain what these medicines are commonly used for.
        
        """

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=450
            )

            return {
            "agent": self.name,
            "query": query,
            "answer": response.choices[0].message.content,
            "sources": [
                {
                    "title": "Common Treatment Database",
                    "url": ""
                }
            ],
            "status": "success"
        }

        drug_name = self._extract_drug_name(query)
        print(f"[{self.name}] Drug identified: {drug_name}")

        if drug_name.upper() == "NONE" or len(drug_name) > 40:
            return {
                "agent":  self.name,
                "query":  query,
                "answer": (
                    f"'{query}' doesn't appear to be a specific drug name. "
                    f"Try searching for an actual medicine name, like "
                    f"'Metformin', 'Paracetamol', or 'Amlodipine'."
                ),
                "status": "no_drug_found"
            }

        tool_result = TOOL_DISPATCHER["get_drug_info"](drug_name=drug_name)
        print("========== TOOL RESULT ==========")
        print(tool_result)
        print("Verification URL:", tool_result.get("verification_url"))

        if tool_result["status"] == "failed":
            return {
                "agent":  self.name,
                "query":  query,
                "answer": (
                    f"Could not find information for '{drug_name}'. "
                    f"This may be a less common drug name or formulation. "
                    f"Try the generic name instead (e.g. 'acetaminophen' "
                    f"instead of a brand name)."
                ),
                "status": "failed",
                "error_detail": tool_result.get("error", "")
            }

        # ── Build plain-text content for the LLM prompt ──────────
        # (the LLM only needs the text, not the citation metadata)
        def text_of(field):
            val = tool_result.get(field)
            if isinstance(val, dict):
                return val.get("text", "Not available")
            return val or "Not available"

        prompt_data = {
            "purpose":       text_of("purpose"),
            "usage":         text_of("usage"),
            "side_effects":  text_of("side_effects"),
            "warnings":      text_of("warnings"),
            "interactions":  text_of("interactions"),
        }
        

        prompt = f"""You are a Drug Information Specialist.
        Previous Question:

        
Maximum 150 words.

Use bullet points.

Include only: Purpose, Common side effects

Do not recommend a specific drug over another.

Finish every sentence before ending the response.



Drug Data:
{json.dumps(prompt_data, indent=2)}

Patient Question: {query}
Answer:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 250,
            temperature= 0.3
        )

        # ── Build citation list for display in the UI ────────────
        citations = []
        for field in ["purpose", "usage", "side_effects", "warnings", "interactions"]:
            val = tool_result.get(field)
            if isinstance(val, dict) and val.get("citation"):
                cit = val["citation"]
                citations.append({
                    "field":            field,
                    "section_title":    cit.get("section_title"),
                    "loinc_code":       cit.get("loinc_code"),
                    "product":          cit.get("product"),
                    "verification_url": cit.get("verification_url"),
                })

        return {
            "agent":            self.name,
            "query":            query,
            "drug_name":        drug_name,
            "answer":           response.choices[0].message.content,
            "sources": [
    {
        "title": "DailyMed",
        "url": tool_result.get("verification_url", "")
    },
    {
        "title": "RxNorm",
        "url": "https://rxnav.nlm.nih.gov/"
    }
],
            "citations":        citations,
            "product_title":    tool_result.get("product_title"),
            "verification_url": tool_result.get("verification_url"),
            "raw_data":         tool_result,
            "status":           "success"
        }

    def _extract_drug_name(self, query: str) -> str:
        prompt = f"""Extract ONLY the drug name from this query.
If there is no specific drug name mentioned (e.g. the query is about
a category, symptom, or condition instead), respond with exactly: NONE

Query: {query}
Drug name:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 15,
            temperature= 0
        )
        return response.choices[0].message.content.strip()