# tools/tool_disease.py
import chromadb
from sentence_transformers import SentenceTransformer

client = chromadb.PersistentClient(path="./vector_db")
model  = SentenceTransformer("all-MiniLM-L6-v2")

MEDICAL_URLS = {
    "diabetes": {
        "title": "MedlinePlus - Diabetes",
        "url": "https://medlineplus.gov/diabetes.html"
    },
    "hypertension": {
        "title": "MedlinePlus - High Blood Pressure",
        "url": "https://medlineplus.gov/highbloodpressure.html"
    },
    "heart disease": {
        "title": "American Heart Association",
        "url": "https://www.heart.org/"
    },
    "asthma": {
        "title": "MedlinePlus - Asthma",
        "url": "https://medlineplus.gov/asthma.html"
    },
    "fever": {
        "title": "MedlinePlus - Fever",
        "url": "https://medlineplus.gov/fever.html"
    },
    "allergy": {
        "title": "MedlinePlus - Allergy",
        "url": "https://medlineplus.gov/allergy.html"
    }
}

def get_disease_info(disease_name: str) -> dict:
    try:
        collection  = client.get_collection("diseases")
        query_vec   = model.encode(disease_name).tolist()

        results = collection.query(
            query_embeddings=[query_vec],
            n_results=min(5, collection.count())
        )

        if not results["documents"][0]:
            return {"error": f"No info found for '{disease_name}'", "status": "failed"}

        context = "\n\n".join(results["documents"][0])
        sources = [m["source"] for m in results["metadatas"][0]]
        source_info = MEDICAL_URLS.get(
    disease_name.lower(),
    {
        "title": "MedlinePlus",
        "url": "https://medlineplus.gov/"
    }
)

        return {
    "disease": disease_name,
    "context": context,
    "sources": list(set(sources)),
    "official_source": source_info,
    "status": "success"
}

    except Exception as e:
        return {"error": str(e), "status": "failed"}


DISEASE_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_disease_info",
        "description": "Get detailed information about a disease including symptoms, causes, prevention and risk factors",
        "parameters": {
            "type": "object",
            "properties": {
                "disease_name": {
                    "type": "string",
                    "description": "Name of the disease e.g. Diabetes, Hypertension, Cancer"
                }
            },
            "required": ["disease_name"]
        }
    }
}