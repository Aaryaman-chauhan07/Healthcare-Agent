# agents/document_agent.py
import os
from groq import Groq
from dotenv import load_dotenv
from tools import TOOL_DISPATCHER

load_dotenv()

class DocumentAnalysisAgent:
    """
    Agent 4 — Handles OCR, PDF analysis
    and lab report summarization with source verification
    and honest extraction-confidence scoring.
    """
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model  = "llama-3.1-8b-instant"
        self.name   = "Document Analysis Agent"
    def answer_followup(self, query: str, report: dict):
        """
        Answer follow-up questions using the stored lab report.
        """

        prompt = f"""
You are an experienced internal medicine physician.

The patient has already uploaded a laboratory report.

Below is the COMPLETE structured analysis extracted from that report.

Your job is to answer ONLY from this report.

You may:

• Explain lab values
• Explain abnormal findings
• Explain normal findings
• Explain relationships between values
• Infer POSSIBLE diseases if supported by the report
• Suggest which specialist should be consulted
• Explain what additional tests may be needed
maximum word limit to 350 

Never invent laboratory values.

Never make a definitive diagnosis.

If the report is insufficient, clearly say so.

Report:

{report.get("tool_result", {})}

Previous Analysis:

{report.get("answer","")}

Patient Question:

    -----------------------------


    {query}

    Instructions:

1. Answer ONLY using the patient's report.
2. Infer possible medical conditions if supported by the lab values.
3. Explain your reasoning.
4. Do NOT invent values.
5. If the report doesn't contain enough evidence, clearly say so.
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
            max_tokens=800
        )

        return {
            "agent": self.name,
            "query": query,
            "answer": response.choices[0].message.content,
            "sources": report.get("sources", []),
            "status": "success"
        }

    def run(self, query: str, pdf_path: str = None) -> dict:
        print(f"[{self.name}] Processing: {query}")

        if not pdf_path:
            return {
                "agent":  self.name,
                "query":  query,
                "answer": "Please upload a PDF lab report to analyze.",
                "status": "no_file"
            }

        tool_result = TOOL_DISPATCHER["analyze_lab_report"](pdf_path=pdf_path)

        if tool_result["status"] == "failed":
            return {
                "agent":  self.name,
                "query":  query,
                "answer": f"Could not analyze PDF: {tool_result.get('error')}",
                "status": "failed"
            }

        abnormal = tool_result.get("abnormal_findings", [])
        normal   = tool_result.get("normal_findings",   [])
        possible_conditions = []

        tests = {
            item["test"].lower(): item["flag"]
            for item in abnormal
        }

# Diabetes
        if tests.get("glucose") == "HIGH":
            possible_conditions.append(
        "High fasting glucose may be consistent with diabetes or prediabetes."
    )

# High cholesterol
        if tests.get("cholesterol") == "HIGH":
            possible_conditions.append(
        "High cholesterol increases cardiovascular risk."
    )

# High triglycerides
        if tests.get("triglycerides") == "HIGH":
            possible_conditions.append(
        "High triglycerides may indicate dyslipidemia or metabolic syndrome."
    )

# Low hemoglobin
        if tests.get("hemoglobin") == "LOW":
            possible_conditions.append(
        "Low hemoglobin may suggest anemia."
    )

# Kidney disease
        if tests.get("creatinine") == "HIGH":
            possible_conditions.append(
        "High creatinine may indicate reduced kidney function."
    )

# Liver disease
        if tests.get("alt") == "HIGH" or tests.get("ast") == "HIGH":
            possible_conditions.append(
        "Elevated liver enzymes may indicate liver inflammation."
    )

        conditions_text = "\n".join(f"- {c}" for c in possible_conditions)

        if not conditions_text:
            conditions_text = "No obvious condition can be inferred from the extracted abnormalities."

        # Build findings text WITH source citations + confidence for the LLM
        findings_text = ""
        if abnormal:
            findings_text += "ABNORMAL VALUES (with source verification):\n"
            for f in abnormal:
                findings_text += (
                    f"  {f['test'].upper()}: {f['value']} {f['unit']} ({f['flag']})\n"
                    f"    Normal range: {f['normal_range']} (Source: {f['range_source']})\n"
                    f"    Found at: {f['found_at']}\n"
                    f"    Original text: \"{f['exact_text']}\"\n"
                    f"    Extraction confidence: {f.get('confidence_score', 'N/A')}%\n"
                )

        if normal:
            findings_text += "\nNORMAL VALUES (with source verification):\n"
            for f in normal:
                findings_text += (
                    f"  {f['test'].upper()}: {f['value']} {f['unit']} \u2713 "
                    f"(confidence: {f.get('confidence_score', 'N/A')}%)\n"
                    f"    Found at: {f['found_at']}\n"
                )

        overall_confidence = tool_result.get("overall_confidence", 0)

        prompt = f"""You are a Lab Report Analysis Specialist.
Explain these lab results in simple, patient-friendly language.
For each abnormal value, mention where it was found in the document
(page/line) so the patient can verify it themselves.
Mention the source of the normal range when discussing abnormal values.
The overall extraction confidence for this document is {overall_confidence}%.
If any value has low confidence (below 70%), flag it clearly as
possibly needing manual verification against the original document.
Do NOT diagnose — only explain what the values mean.
Always recommend consulting a doctor for interpretation.
End with a note that all values can be verified against the original document.

Lab Results:
{findings_text}

Possible Conditions:
{conditions_text}

Summary:
{tool_result.get('summary', '')} 

Patient Question: {query}
Explanation:"""

        response = self.client.chat.completions.create(
            model      = self.model,
            messages   = [{"role": "user", "content": prompt}],
            max_tokens = 400,
            temperature= 0.3
        )
        tool_result["llm_answer"] = response.choices[0].message.content

        return {
    "agent": self.name,
    "query": query,
    "answer": response.choices[0].message.content,
    "tool_result": tool_result,

    "abnormal_count": len(abnormal),
    "normal_count": len(normal),
    "abnormal_findings": abnormal,
    "normal_findings": normal,
    "extracted_values": tool_result.get("extracted_values", {}),
    "verification_note": tool_result.get("verification_note", ""),
    "overall_confidence": overall_confidence,
    "confidence_breakdown": tool_result.get("confidence_breakdown", {}),
    "low_confidence_flags": tool_result.get("low_confidence_flags", []),

    "sources": [
        {
            "title": "MedlinePlus - Lab Tests",
            "url": "https://medlineplus.gov/lab-tests/"
        }
    ],

    "status": "success"
}