
import chromadb
from pathlib import Path

from app.services.embedder import generate_embeddings


BASE_DIR = Path(__file__).resolve().parents[2]
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="nusantaramed_kb"
)


def index_documents(documents):
    """Menyimpan dokumen dan embedding ke ChromaDB."""

    documents = [
    doc for doc in documents
    if str(doc["is_active"]).strip().lower() == "true"
]

    if not documents:
        return 0

    ids = [
        doc["chunk_id"]
        for doc in documents
    ]

    texts = [
        doc["text"]
        for doc in documents
    ]

    metadatas = [
        {
            "doc_id": doc["doc_id"],
            "department": doc["department"],
            "is_active": str(doc["is_active"])
        }
        for doc in documents
    ]

    embeddings = generate_embeddings(texts)

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )

    return len(ids)


def search_documents(question, top_k=2):
    query_embedding = generate_embeddings([question])

    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=min(top_k, collection.count()),
        where={"is_active": "True"}
    )

    print("HASIL PENCARIAN:", results)
    
    return results
