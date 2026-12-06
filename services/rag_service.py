import uuid


def process_rag(question: str):

    return {
        "answer": "Ini adalah contoh jawaban dari sistem RAG.",
        "citations": [
            {
                "doc_id": "DOC-001",
                "chunk_id": "CH-001",
                "doc_title": "Dokumen Kebijakan",
                "section_title": "Ketentuan Umum"
            }
        ],
        "trace_id": f"trace_{uuid.uuid4().hex[:10]}",
        "confidence_label": "high",
        "reason_code": "answered"
    }