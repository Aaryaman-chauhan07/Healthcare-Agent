# api/main.py
import os
import shutil
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from agents import MultiAgentSupervisor
from memory.chat_memory import memory


load_dotenv()
import uuid

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Stores every uploaded report
PDF_STORE = {}


# Current active report
CURRENT_PDF_ID = None
def get_current_report():
    global CURRENT_PDF_ID

    if not CURRENT_PDF_ID:
        return None

    return PDF_STORE.get(CURRENT_PDF_ID)

# ── Initialize FastAPI ───────────────────────────────────────────
app = FastAPI(
    title       = "Healthcare AI Assistant API",
    description = "Agentic AI Healthcare Assistant",
    version     = "1.0.0"
)

# ── CORS (allows Streamlit to call this API) ─────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite React
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ── Initialize Supervisor Agent ──────────────────────────────────
print("Loading Multi-Agent System...")
supervisor = MultiAgentSupervisor()
print("Ready!")

# ── Request Models ───────────────────────────────────────────────
class QueryRequest(BaseModel):
    query: str

class MultiAgentRequest(BaseModel):
    query: str

# ── Routes ───────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "message": "Healthcare AI Assistant API",
        "status":  "running",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {
        "status":  "healthy",
        "agents":  list(supervisor.agents.keys()),
        "message": "All systems operational"
    }

@app.post("/query")
def query(request: QueryRequest):
    """
    Main query endpoint.
    Auto-routes to correct agent.
    """
    try:
        global CURRENT_PDF

        pdf_path = None

        if CURRENT_PDF_ID:
            pdf_path = PDF_STORE[CURRENT_PDF_ID]["path"]

        report = None

        if CURRENT_PDF_ID:
            report = PDF_STORE[CURRENT_PDF_ID].get("analysis")

        report_data = None

        if CURRENT_PDF_ID:
            pdf_path = PDF_STORE[CURRENT_PDF_ID]["path"]
            report_data = PDF_STORE[CURRENT_PDF_ID].get("analysis")

        result = supervisor.run(
    request.query,
    pdf_path=pdf_path,
    report_data=report_data
)
        memory.save(request.query, result["answer"])
        
        print(result)
        return {
            "success": True,
            "query":   request.query,
            "answer":  result["answer"],
            "agent":   result.get("supervisor_route", "unknown"),
            "sources": result.get("sources", []),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/query/multi")
def query_multi(request: MultiAgentRequest):
    """
    Multi-agent query endpoint.
    Runs multiple agents and combines results.
    """
    try:
        result = supervisor.run_multi(request.query)
        return {
            "success":     True,
            "query":       request.query,
            "answer":      result["answer"],
            "agents_used": result.get("agents_used", []),
            "sources":     result.get("sources", []),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/analyze/lab")
async def analyze_lab(
    file:  UploadFile = File(...),
    query: str        = Form(default="Analyze this lab report")
):
    """
    Lab report analysis endpoint.
    Accepts PDF upload and returns analysis.
    """
    try:
        # Save uploaded file temporarily
        global CURRENT_PDF_ID

        filename = f"{uuid.uuid4()}_{file.filename}"
        temp_path = os.path.join(UPLOAD_FOLDER, filename)

        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            pdf_id = str(uuid.uuid4())

            PDF_STORE[pdf_id] = {
                "id": pdf_id,
                "name": file.filename,
                "path": temp_path
            }

            CURRENT_PDF_ID = pdf_id

        

        # Run document agent
        result = supervisor.run(
    query,
    pdf_path=PDF_STORE[CURRENT_PDF_ID]["path"]
)
        PDF_STORE[CURRENT_PDF_ID]["analysis"] = result


        return {
    "success": True,
    "filename": file.filename,
    "pdf_id": CURRENT_PDF_ID,
    "message": "Report uploaded successfully.",
    "answer": "What would you like to know about your report?"
}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/drug")
def drug_info(request: QueryRequest):
    """Drug information endpoint"""
    try:
        result = supervisor.agents["drug"].run(request.query)
        return {
            "success":          True,
            "answer":           result["answer"],
            "sources":          result.get("sources", []),
            "citations":        result.get("citations", []),
            "product_title":    result.get("product_title"),
            "verification_url": result.get("verification_url"),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/research")
def research(request: QueryRequest):
    """Medical research endpoint"""
    try:
        result = supervisor.agents["research"].run(request.query)
        return {
            "success":     True,
            "answer":      result["answer"],
            "paper_count": result.get("paper_count", 0),
            "papers":      result.get("papers", []),
            "sources":     result.get("sources", []),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/appointment")
def appointment(request: QueryRequest):
    """Appointment booking endpoint"""
    try:
        result = supervisor.agents["appointment"].run(request.query)
        return {
            "success":      True,
            "answer":       result["answer"],
            "specialty":    result.get("specialty", ""),
            "appointments": result.get("appointments", []),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/agents")
def list_agents():
    """List all available agents"""
    return {
        "agents": [
            {"name": "Medical Knowledge Agent", "key": "medical",     "handles": "Diseases, symptoms, medical concepts"},
            {"name": "Drug Information Agent",  "key": "drug",        "handles": "Medications, side effects, warnings"},
            {"name": "Research Agent",          "key": "research",    "handles": "Medical research, clinical studies"},
            {"name": "Document Analysis Agent", "key": "document",    "handles": "Lab reports, PDFs, OCR"},
            {"name": "Appointment Agent",       "key": "appointment", "handles": "Scheduling, doctor availability"},
        ]
    }
@app.get("/reports")
def get_reports():
    return list(PDF_STORE.values())
@app.post("/reports/select/{pdf_id}")
def select_report(pdf_id: str):

    global CURRENT_PDF_ID

    if pdf_id not in PDF_STORE:
        return {
            "success": False,
            "error": "Report not found"
        }

    CURRENT_PDF_ID = pdf_id

    return {
        "success": True,
        "current": PDF_STORE[pdf_id]
    }
