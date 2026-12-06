
import uuid

from app.services.knowledge_base import (
    load_knowledge_base,
    validate_citations
)

from app.services.vector_store import (
    index_documents,
    search_documents
)


def process_rag(question: str):
    # 1. Membaca dataset
    documents = load_knowledge_base()

    # 2. Memastikan dokumen aktif sudah di-index
    index_documents(documents)

    # 3. Melakukan semantic search
    results = search_documents(question, top_k=2)

    retrieved_chunks = []

    if results["ids"] and results["ids"][0]:
        for i, chunk_id in enumerate(results["ids"][0]):

            # Mengambil nilai distance
            distance = results["distances"][0][i]

            # Hanya mengambil dokumen dengan distance <= 1.0
            if distance > 1.0:
                continue

            metadata = results["metadatas"][0][i]

            retrieved_chunks.append({
                "doc_id": metadata["doc_id"],
                "chunk_id": chunk_id,
                "department": metadata["department"],
                "text": results["documents"][0][i]
            })

    # 4. Jika tidak ada dokumen relevan
    if not retrieved_chunks:
        return {
            "answer": "Tidak ditemukan dokumen yang relevan.",
            "citations": [],
            "trace_id": f"trace_{uuid.uuid4().hex[:10]}",
            "confidence_label": "low",
            "reason_code": "no_relevant_context"
        }

    # 5. Validasi citation
    llm_citations = [
        item["chunk_id"]
        for item in retrieved_chunks
    ]

    status, invalid_ids = validate_citations(
        llm_citations,
        retrieved_chunks
    )

    if status != "VALID":
        raise ValueError(f"Citation tidak valid: {invalid_ids}")

    # 6. Membentuk konteks jawaban
    context = "\n".join(
        f"[CHUNK_ID: {item['chunk_id']} | "
        f"DEPT: {item['department']}] "
        f"Teks: {item['text']}"
        for item in retrieved_chunks
    )

    return {
        "answer": context,
        "citations": [
            {
                "doc_id": item["doc_id"],
                "chunk_id": item["chunk_id"],
                "doc_title": item["department"],
                "section_title": item["chunk_id"]
            }
            for item in retrieved_chunks
        ],
        "trace_id": f"trace_{uuid.uuid4().hex[:10]}",
        "confidence_label": "medium",
        "reason_code": "answered"
    }
