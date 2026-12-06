
from app.services.knowledge_base import load_knowledge_base
from app.services.vector_store import (
    index_documents,
    search_documents
)

# Membaca dataset
documents = load_knowledge_base()

# Memasukkan dokumen ke ChromaDB
total = index_documents(documents)

print("Dokumen berhasil di-index:", total)

# Mencoba pencarian semantic
question = "Bagaimana menangani pasien dalam kondisi gawat darurat?"

results = search_documents(question, top_k=2)

print("\nHASIL SEMANTIC SEARCH:")

for doc_id, text in zip(
    results["ids"][0],
    results["documents"][0]
):
    print("Chunk ID:", doc_id)
    print("Isi:", text)
    print("--------------------")
