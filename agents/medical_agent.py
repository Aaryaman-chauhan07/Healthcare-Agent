# agents/medical_agent.py
import os
from groq import Groq
from dotenv import load_dotenv
from tools import TOOL_DISPATCHER
from rag   import RAGEngine
load_dotenv()

class MedicalKnowledgeAgent:
    """
    Agent 1 — Handles disease info,
    symptoms and medical concepts
    """
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model  = "llama-3.1-8b-instant"
        self.rag    = RAGEngine()
        self.name   = "Medical Knowledge Agent"

    def run(self, query: str) -> dict:
        print(f"[{self.name}] Processing: {query}")

        # Step 1: Get from RAG knowledge base
        rag_result = self.rag.query(query)

        # Step 2: Also search disease tool
        tool_result = TOOL_DISPATCHER["get_disease_info"](
            disease_name=query
        )
        

        # Step 3: Combine and generate answer
        context = f"""
RAG Knowledge Base Result:
{rag_result['answer']}

Disease Tool Result:
{tool_result.get('context', '')[:500]}
"""
        
        prompt = f"""You are a Medical Knowledge Specialist.
Answer this medical question using the context below.
Be concise.

Rules:
- Answer in 4-6 bullet points.
- Maximum 180 words.
- Mention only the most important information.
- Do not repeat information.
- End with a one-line disclaimer.


Context: {context}
Question: {query}
Answer:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 400,
            temperature= 0.3
        )
        SOURCE_MAP = {
    "diabetes.txt": {
        "title": "MedlinePlus - Diabetes",
        "url": "https://medlineplus.gov/diabetes.html"
    },
    "heart.txt": {
        "title": "American Heart Association",
        "url": "https://www.heart.org/"
    },
    "healthcare.txt": {
        "title": "World Health Organization",
        "url": "https://www.who.int/"
    },
    "patient.txt": {
        "title": "MedlinePlus",
        "url": "https://medlineplus.gov/"
    },
    "hospital.txt": {
        "title": "CDC",
        "url": "https://www.cdc.gov/"
    },
    "report.txt": {
        "title": "Lab Tests Online",
        "url": "https://labtestsonline.org/"
    }
}

        sources = []

# Official disease source
        if tool_result.get("official_source"):
            sources.append(tool_result["official_source"])

# RAG document sources
        for src in rag_result.get("sources", []):

            if src in SOURCE_MAP:
                sources.append(SOURCE_MAP[src])
            else:
                sources.append({
            "title": src,
            "url": ""
                })

# Remove duplicate sources
        unique_sources = []
        seen = set()

        for s in sources:
            if s["title"] not in seen:
                unique_sources.append(s)
                seen.add(s["title"])

        return {
    "agent": self.name,
    "query": query,
    "answer": response.choices[0].message.content,
    "sources": [tool_result.get(
        "official_source",
        {
            "title": "MedlinePlus",
            "url": "https://medlineplus.gov/"
        }
    )],
    "status": "success"
}
