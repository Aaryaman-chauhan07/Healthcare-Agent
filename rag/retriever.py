# rag/retriever.py
import chromadb
from sentence_transformers import SentenceTransformer

client = chromadb.PersistentClient(path="./vector_db")
model  = SentenceTransformer("all-MiniLM-L6-v2")

def retrieve_context(query: str, collection_name: str, top_k: int = 3) -> dict:
    try:
        collection  = client.get_collection(collection_name)
        query_embed = model.encode(query).tolist()
        results     = collection.query(
            query_embeddings=[query_embed],
            n_results=min(top_k, collection.count())
        )

        chunks    = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        if not chunks:
            return {"context": "", "sources": [], "found": False}

        context_parts = []
        sources       = []

        for i, (chunk, meta, dist) in enumerate(zip(chunks, metadatas, distances)):
            source = meta.get("source", "unknown")
            sources.append(source)
            context_parts.append(f"[Source {i+1}: {source}]\n{chunk}")

        return {
            "context": "\n\n".join(context_parts),
            "sources": list(set(sources)),
            "found":   True,
            "scores":  [round(1 - d, 3) for d in distances]
        }

    except Exception as e:
        return {"context": "", "sources": [], "found": False, "error": str(e)}


def smart_retrieve(query: str, top_k: int = 3) -> dict:
    """Auto-detect best collection from query keywords"""
    q = query.lower()

    if any(w in q for w in ["drug", "medicine", "tablet", "dose",
                             "side effect", "pill", "medication"]):
        return retrieve_context(query, "drugs", top_k)

    if any(w in q for w in ["visiting", "admission", "insurance",
                             "appointment", "hours", "hospital", "faq"]):
        return retrieve_context(query, "hospital_faqs", top_k)

    if any(w in q for w in ["treat",
    "treated",
    "treatment",
    "therapy",
    "management",
    "manage",
    "managed",
    "guideline",
    "protocol",
    "first line",
    "first-line",
    "medicine",
    "medicines",
    "drug",
    "drugs"]):
        return retrieve_context(query, "guidelines", top_k)

    if any(w in q for w in ["report", "specialty", "procedure",
                             "surgery", "medical record"]):
        return retrieve_context(query, "patient_education", top_k)

    # Default: search diseases
    return retrieve_context(query, "diseases", top_k)