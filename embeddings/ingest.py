# embeddings/ingest.py
import os
import chromadb
from sentence_transformers import SentenceTransformer

print("Initializing ChromaDB...")
client = chromadb.PersistentClient(path="./vector_db")
model  = SentenceTransformer("all-MiniLM-L6-v2")
print("Model loaded!")

# Create collections
collections = {
    "diseases":          client.get_or_create_collection("diseases"),
    "drugs":             client.get_or_create_collection("drugs"),
    "guidelines":        client.get_or_create_collection("guidelines"),
    "hospital_faqs":     client.get_or_create_collection("hospital_faqs"),
    "patient_education": client.get_or_create_collection("patient_education"),
}

def chunk_text(text, chunk_size=300, overlap=50):
    words  = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i: i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks

def ingest_folder(folder_path, collection, category):
    if not os.path.exists(folder_path):
        print(f"  Folder not found: {folder_path}")
        return

    files = [f for f in os.listdir(folder_path) if f.endswith(".txt")]
    if not files:
        print(f"  No .txt files in {folder_path}")
        return

    print(f"\nIngesting {len(files)} files from '{category}'...")

    for filename in files:
        filepath = os.path.join(folder_path, filename)
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        chunks   = chunk_text(text)
        doc_name = filename.replace(".txt", "")

        for i, chunk in enumerate(chunks):
            embedding = model.encode(chunk).tolist()
            chunk_id  = f"{doc_name}_chunk_{i}"

            collection.add(
                ids        = [chunk_id],
                embeddings = [embedding],
                documents  = [chunk],
                metadatas  = [{
                    "source":   filename,
                    "category": category,
                    "chunk_id": i,
                    "doc_name": doc_name
                }]
            )

        print(f"  {filename}: {len(chunks)} chunks stored")

# Run ingestion for all folders
KB = "knowledge_base"
ingest_folder(f"{KB}/diseases",          collections["diseases"],          "diseases")
ingest_folder(f"{KB}/drugs",             collections["drugs"],             "drugs")
ingest_folder(f"{KB}/guidelines",        collections["guidelines"],        "guidelines")
ingest_folder(f"{KB}/hospital_faqs",     collections["hospital_faqs"],     "hospital_faqs")
ingest_folder(f"{KB}/patient_education", collections["patient_education"], "patient_education")

print("\nKnowledge Base ingestion complete!")
print("\nCollection sizes:")
for name, col in collections.items():
    print(f"  {name}: {col.count()} chunks")