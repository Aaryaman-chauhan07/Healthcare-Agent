# agents/research_agent.py
import os
import json
from groq import Groq
from dotenv import load_dotenv
from tools import TOOL_DISPATCHER

load_dotenv()

class ResearchAgent:
    """
    Agent 3 — Handles medical research,
    clinical studies and publications
    """
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model  = "llama-3.1-8b-instant"
        self.name   = "Research Agent"

    def run(self, query: str) -> dict:
        print(f"[{self.name}] Processing: {query}")

        # Search PubMed
        tool_result = TOOL_DISPATCHER["search_medical_research"](
            topic=query,
            max_results=5
        )

        if tool_result["status"] == "failed":
            return {
                "agent":  self.name,
                "query":  query,
                "answer": "No research papers found for this topic.",
                "status": "failed"
            }

        # Format papers for display
        papers_text = ""
        for i, paper in enumerate(tool_result.get("papers", []), 1):
            papers_text += f"""
Paper {i}:
Title:   {paper['title']}
Authors: {', '.join(paper['authors'])}
Journal: {paper['journal']}
Date:    {paper['date']}
Link:    {paper['link']}
"""

        # Generate summary
        prompt = f"""You are a Medical Research Specialist.
Summarize these research papers for a healthcare professional.
Highlight key findings and clinical relevance.
List all papers with their links as references.

Papers Found:
{papers_text}

Research Query: {query}
Summary:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 700,
            temperature= 0.3
        )

        return {
    "agent": self.name,
    "query": query,
    "answer": response.choices[0].message.content,

    "papers": tool_result.get("papers", []),
    "paper_count": tool_result.get("count", 0),

    "sources": [
        {
            "title": paper.get("title", "Research Paper"),
            "url": paper.get("link", "")
        }
        for paper in tool_result.get("papers", [])
    ],

    "status": "success"
}