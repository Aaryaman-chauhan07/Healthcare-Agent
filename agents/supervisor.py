# agents/supervisor.py
import os
import json
from groq import Groq
from dotenv import load_dotenv
from websockets import route

from tools import ALL_TOOL_SCHEMAS, TOOL_DISPATCHER
from rag   import RAGEngine
from agents.dataset_agent import search_dataset
load_dotenv()

class SupervisorAgent:
    """
    Supervisor Agent — decides whether to:
    1. Use RAG (knowledge base search)
    2. Call a specific tool
    3. Call multiple tools together
    """

    def __init__(self):
        self.client  = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model   = "llama-3.1-8b-instant"
        self.rag     = RAGEngine()
        self.history = []
    

    def route_query(self, user_query: str) -> str:
        """
        Decide which tool or RAG to use
        based on the user query
        """
        query_lower = user_query.lower()

        # ── Rule-based routing first (fast) ─────────────────────

        # Lab report — needs PDF file
        if any(w in query_lower for w in [
            "analyze", "report", "blood test",
            "lab", "pdf", "scan"
        ]):
            return "lab_tool"

        # Drug information
        if any(w in query_lower for w in [
            "drug", "medicine", "tablet", "pill",
            "dose", "dosage", "side effect",
            "medication", "paracetamol", "metformin",
            "amlodipine", "antibiotic"
        ]):
            return "drug_tool"

        # Research papers
        if any(w in query_lower for w in [
            "research", "study", "studies", "paper",
            "clinical", "trial", "journal", "latest",
            "recent", "published"
        ]):
            return "research_tool"

        # Appointment booking
        if any(w in query_lower for w in [
            "appointment", "doctor", "book", "slot",
            "available", "cardiologist", "neurologist",
            "specialist", "schedule", "visit"
        ]):
            # Check if also needs disease info
            if any(w in query_lower for w in [
                "and", "also", "summarize",
                "explain", "what is", "tell me"
            ]):
                return "multi_tool"
            return "appointment_tool"
        # Dataset Search
        if any(w in query_lower for w in [
            "dataset",
            "csv",
            "record",
            "records",
            "statistics",
            "count",
            "average",
            "mean",
            "patient",
            "patients",
            "hospital",
            "appointment data",
            "heart data",
            "diabetes data"
        ]):
            return "dataset_tool"

        # Disease information — use RAG
        if any(w in query_lower for w in [
            "disease", "symptom", "cause", "prevention",
            "diabetes", "hypertension", "cancer",
            "malaria", "fever", "infection", "condition"
        ]):
            return "rag"

        # Default: use RAG
        return "rag"

    def run(self, user_query: str, pdf_path: str = None) -> dict:
        """
        Main entry point — routes and executes query
        """
        print(f"\nQuery: {user_query}")
        route = self.route_query(user_query)
        print("=" * 50)
        print("USER:", user_query)
        print("ROUTE:", route)
        print("=" * 50)
        print(f"Routing to: {route}")

        # ── RAG ─────────────────────────────────────────────────
        if route == "rag":

            result = self.rag.query(user_query)

            sources = []

            for source in result["sources"]:
                sources.append({
                    "title": source,
                    "url": ""
                })

            return {
                "query": user_query,
                "route": "RAG Knowledge Base",
                "answer": result["answer"],
                "sources": sources,
                "type": "rag"
            }
        # ── Dataset Tool ─────────────────────────────────────────
        elif route == "dataset_tool":

            dataset_result = search_dataset(user_query)

            if dataset_result is None:
                return {
                    "query": user_query,
                    "route": "Dataset Search",
                    "answer": "No matching records were found in the datasets.",
                    "sources": ["CSV Dataset"],
                    "type": "dataset"
                }

            prompt = f"""
        You are a Healthcare Data Analyst.

        Use ONLY the dataset below to answer.

        Dataset:

        {dataset_result}

        Question:

        {user_query}

        Give a clear explanation instead of simply printing rows.
        """

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2,
                max_tokens=700
            )

            return {
                "query": user_query,
                "route": "Dataset Search",
                "answer": response.choices[0].message.content,
                "sources": ["CSV Dataset"],
                "data": dataset_result,
                "type": "dataset"
            }

        # ── Drug Tool ────────────────────────────────────────────
        elif route == "drug_tool":
            # Extract drug name using LLM
            drug_name = self._extract_entity(user_query, "drug name")
            tool_result = TOOL_DISPATCHER["get_drug_info"](drug_name=drug_name)
            answer = self._generate_answer(user_query, tool_result)
            return {
    "query": user_query,
    "route": "Drug Information Tool",
    "answer": answer,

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

    "data": tool_result,
    "type": "tool"
}

        # ── Research Tool ────────────────────────────────────────
        elif route == "research_tool":
            tool_result = TOOL_DISPATCHER["search_medical_research"](
                topic=user_query
            )
            answer = self._generate_answer(user_query, tool_result)
            return {
                "query":    user_query,
                "route":    "Research Search Tool",
                "answer":   answer,
                "sources":  ["PubMed API"],
                "data":     tool_result,
                "type":     "tool"
            }

        # ── Appointment Tool ─────────────────────────────────────
        elif route == "appointment_tool":
            specialty = self._extract_entity(user_query, "medical specialty")
            tool_result = TOOL_DISPATCHER["find_appointment"](
                specialty=specialty
            )
            answer = self._generate_answer(user_query, tool_result)
            return {
                "query":    user_query,
                "route":    "Appointment Assistant Tool",
                "answer":   answer,
                "sources":  ["Hospital Database"],
                "data":     tool_result,
                "type":     "tool"
            }

        # ── Lab Report Tool ──────────────────────────────────────
        elif route == "lab_tool":
            if not pdf_path:
                return {
                    "query":  user_query,
                    "route":  "Lab Report Analyzer",
                    "answer": "Please upload a PDF lab report file to analyze.",
                    "type":   "error"
                }
            tool_result = TOOL_DISPATCHER["analyze_lab_report"](
                pdf_path=pdf_path
            )
            answer = self._generate_answer(user_query, tool_result)
            return {
                "query":    user_query,
                "route":    "Lab Report Analyzer",
                "answer":   answer,
                "sources":  ["Uploaded PDF"],
                "data":     tool_result,
                "type":     "tool"
            }

        # ── Multi Tool ───────────────────────────────────────────
        elif route == "multi_tool":
            return self._run_multi_tool(user_query)

        # ── Fallback ─────────────────────────────────────────────
        else:
            result = self.rag.query(user_query)
            return {
                "query":   user_query,
                "route":   "RAG (fallback)",
                "answer":  result["answer"],
                "sources": result["sources"],
                "type":    "rag"
            }

    def _run_multi_tool(self, user_query: str) -> dict:
        """
        Run multiple tools together and combine results.
        Example: Find a cardiologist AND summarize hypertension
        """
        print("Running multiple tools in parallel...")
        results = {}

        # Run appointment tool
        specialty   = self._extract_entity(user_query, "medical specialty")
        appt_result = TOOL_DISPATCHER["find_appointment"](specialty=specialty)
        results["appointment"] = appt_result

        # Run RAG for disease info
        rag_result  = self.rag.query(user_query)
        results["knowledge"] = rag_result

        # Combine both results into one answer
        combined_context = f"""
APPOINTMENT INFORMATION:
{json.dumps(appt_result, indent=2)[:500]}

MEDICAL KNOWLEDGE:
{rag_result['answer'][:500]}
"""
        final_answer = self._generate_combined_answer(
            user_query,
            combined_context
        )

        return {
            "query":    user_query,
            "route":    "Multi-Tool (Appointment + RAG)",
            "answer":   final_answer,
            "sources":  ["Hospital Database", "Knowledge Base"],
            "data":     results,
            "type":     "multi_tool"
        }

    def _extract_entity(self, query: str, entity_type: str) -> str:
        """
        Use LLM to extract specific entity from query.
        Example: extract drug name from "tell me about Metformin"
        """
        prompt = f"""Extract the {entity_type} from this query.
Return ONLY the {entity_type}, nothing else.
No explanation, no punctuation.

Query: {query}
{entity_type}:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 20,
            temperature= 0
        )
        return response.choices[0].message.content.strip()

    def _generate_answer(self, query: str, tool_data: dict) -> str:
        """
        Use LLM to generate natural language answer
        from raw tool output data
        """
        prompt = f"""You are a Healthcare Information Assistant.
Use this data to answer the user's question clearly.
Never provide a final medical diagnosis.
Always recommend consulting a doctor.
Add a disclaimer at the end.

Tool Data:
{json.dumps(tool_data, indent=2)[:1500]}

User Question: {query}

Answer:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 800,
            temperature= 0.3
        )
        return response.choices[0].message.content.strip()

    def _generate_combined_answer(self, query: str, context: str) -> str:
        """
        Generate answer combining multiple tool results
        """
        prompt = f"""You are a Healthcare Information Assistant.
Combine this information to answer the user comprehensively.
Never diagnose. Always recommend consulting a doctor.

Combined Information:
{context}

User Question: {query}

Comprehensive Answer:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 1000,
            temperature= 0.3
        )
        return response.choices[0].message.content.strip()