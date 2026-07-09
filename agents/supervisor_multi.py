# agents/supervisor_multi.py
import os
from unittest import result
from groq import Groq
from dotenv import load_dotenv


from .medical_agent     import MedicalKnowledgeAgent
from .drug_agent        import DrugInformationAgent
from .research_agent    import ResearchAgent
from .document_agent    import DocumentAnalysisAgent
from .appointment_agent import AppointmentAgent
from memory.chat_memory import memory
load_dotenv()

class MultiAgentSupervisor:
    """
    Supervisor — coordinates all 5 agents.
    Decides which agent handles each query.
    """
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model  = "llama-3.1-8b-instant"
        self.name   = "Supervisor Agent"

        # Initialize all agents
        print("Initializing all agents...")
        self.agents = {
            "medical":     MedicalKnowledgeAgent(),
            "drug":        DrugInformationAgent(),
            "research":    ResearchAgent(),
            "document":    DocumentAnalysisAgent(),
            "appointment": AppointmentAgent(),
        }
        print("All agents ready!")

    def route(self, query: str, pdf_path: str = None) -> str:
        """Decide which agent should answer"""

        q = query.lower()
        print("Routing query:", q)

        # If a PDF is already uploaded and the user asks about it
        if pdf_path and any(word in q for word in [
        "report",
        "lab",
        "blood",
        "result",
        "value",
        "hemoglobin",
        "glucose",
        "cholesterol",
        "my report",
        "my pdf",
        "this report",
        "this pdf"
        "my report",
    "this report",
    "the report",
    "my lab",
    "this lab",
    "my blood test",
    "this blood test",
    "my results",
    "these results",
    "my values",
    "this value",
    "my cholesterol",
    "my glucose",
    "my hemoglobin",
    "my creatinine",
    "is it normal",
    "is this normal"
        ]):
            return "document"

    # Document upload
        if any(w in q for w in [
        "report",
        "lab",
        "blood test",
        "pdf",
        "analyze",
        "scan"
        ]):
            return "document"

    # Research
        research_keywords = [
    "research",
    "research paper",
    "research papers",
    "study",
    "studies",
    "clinical trial",
    "journal",
    "publication",
    "published",
    "pubmed"
]
        if any(keyword in q for keyword in research_keywords):
            return "research"

    # Appointment
        if any(w in q for w in [
        "appointment",
        "book",
        "doctor",
        "slot",
        "cardiologist",
        "neurologist",
        "specialist",
        "schedule",
        "visit"
        ]):
            return "appointment"
        
        medicine_words = [
    "medicine",
    "medication",
    "drug",
    "tablet",
    "pill",
    "capsule",
    "treatment",
    "what medicine",
    "what should i take",
    "which medicine", 
    "used for",
    "prescribed",
    "take for",
    "take",
    "start",
    "started",
    "first line",
    "first-line",
    "therapy",
    "treat",
    "manage",
    "management",
    "side effect",
    "side effects",
    "dose",
    "dosage"
]
        diseases = [
    "diabetes",
    "hypertension",
    "dengue",
    "malaria",
    "covid",
    "asthma",
    "arthritis",
    "heart failure",
    "cholesterol",
    "thyroid"
]
        if (
            any(d in q for d in diseases)
            and any(w in q for w in medicine_words)
        ):
            return "drug"

        if any(word in q for word in medicine_words):
            return "drug"

    # Drug detection
        try:
            drug_name = self.agents["drug"]._extract_drug_name(query)

            if (
                drug_name
                and drug_name.upper() != "NONE"
                and len(drug_name) < 40
            ):
                print(f"[Supervisor] Drug detected: {drug_name}")
                return "drug"

        except Exception as e:
            print("Drug detection failed:", e)

        return "medical"

    def run(
    self,
    query: str,
    pdf_path: str = None,
    report_data: dict = None
) -> dict:
        print("INSIDE DRUG AGENT")

        print(f"\n[{self.name}] Received: {query}")
        history = memory.get()

        last_question = history.get("question", "")
        last_answer = history.get("answer", "")

    # -----------------------------
    # If a PDF is currently active,
    # always use the Document Agent.
    # -----------------------------
        followup_keywords = [
    "do i",
    "am i",
    "my",
    "should i",
    "is my",
    "what disease",
    "what condition",
    "why",
    "risk",
    "normal",
    "high",
    "low",
    "hemoglobin",
    "creatinine",
    "platelet",
    "wbc",
    "rbc",
    "hba1c",
     "its",
    "it",
    "them",
    "their",
    "those",
    "what about",
    "and",
    "also",
    "side effects",
    "symptoms",
    "treatment",
    "medicine",
    "medicines",
    "dose",
    "dosage",
    "causes",
    "prevention",
    
]
        context_query = query

        if (
    last_question
    and any(word in query.lower() for word in followup_keywords)
        ):
            context_query = f"""
Previous Question:
{last_question}

Previous Answer:
{last_answer}

Current Question:
{query}
"""
        if pdf_path:
            print(f"[{self.name}] Using stored report analysis.")
            return self.agents["document"].run(
    query=context_query,
    pdf_path=pdf_path
)

        agent_key = self.route(query, pdf_path)

        print(f"[{self.name}] Routing to: {agent_key}")

        agent = self.agents[agent_key]

        if agent_key == "document":
            result = agent.run(context_query, pdf_path=pdf_path)
        else:
            result = agent.run(context_query)

        result["supervisor_route"] = agent_key
        

        return result
    

    def run_multi(self, query: str) -> dict:
        """
        Run multiple agents and combine results.
        Used for complex queries needing multiple sources.
        """
        print(f"\n[{self.name}] Multi-agent run: {query}")

        results = {}

        # Always run medical agent
        results["medical"] = self.agents["medical"].run(query)

        # Also run research if topic warrants it
        results["research"] = self.agents["research"].run(query)

        # Combine answers
        combined = f"""
Medical Knowledge:
{results['medical']['answer'][:400]}

Recent Research:
{results['research']['answer'][:400]}
"""
        prompt = f"""You are a Healthcare Supervisor Agent.
Be concise.

Rules:
- Answer in 4-6 bullet points.
- Maximum 180 words.
- Mention only the most important information.
- Do not repeat information.
- End with a one-line disclaimer.

{combined}

Original Question: {query}
Combined Answer:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 1000,
            temperature= 0.3
        )

        return {
            "query":             query,
            "supervisor_route":  "multi_agent",
            "answer":            response.choices[0].message.content,
            "agents_used":       list(results.keys()),
            "individual_results":results,
            "status":            "success"
        }