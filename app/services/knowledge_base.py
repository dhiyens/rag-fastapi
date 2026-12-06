
import csv
from pathlib import Path


# Lokasi dataset
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = BASE_DIR / "data" / "nusantaramed_kb.csv"


def load_knowledge_base():
    """Membaca dataset knowledge base dari file CSV."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATA_FILE}"
        )

    with open(DATA_FILE, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def filter_structured_context(df, requested_department):
    """Mengambil dokumen aktif sesuai departemen."""

    filtered_documents = []

    for row in df:
        is_active = str(row["is_active"]).strip().lower() == "true"
        department_match = (
            row["department"].strip().lower()
            == requested_department.strip().lower()
        )

        if is_active and department_match:
            context = (
                f"[CHUNK_ID: {row['chunk_id']} | "
                f"DEPT: {row['department']}] "
                f"Teks: {row['text']}"
            )

            filtered_documents.append({
                "doc_id": row["doc_id"],
                "chunk_id": row["chunk_id"],
                "department": row["department"],
                "text": row["text"],
                "structured_context": context
            })

    return filtered_documents


def validate_citations(llm_citations, retrieved_chunks):
    """Memastikan citation berasal dari chunk yang ditemukan."""

    retrieved_ids = {
        str(chunk["chunk_id"])
        if isinstance(chunk, dict)
        else str(chunk)
        for chunk in retrieved_chunks
    }

    invalid_ids = [
        str(citation)
        for citation in llm_citations
        if str(citation) not in retrieved_ids
    ]

    if invalid_ids:
        return "INVALID_CITATION", invalid_ids

    return "VALID", []

import re

def retrieve_by_question(question, documents, top_k=2):
    """Mencari dokumen aktif berdasarkan kecocokan kata."""

    stopwords = {
        "apa", "bagaimana", "berapa", "yang",
        "dan", "di", "ke", "untuk", "dengan",
        "adalah", "apakah", "pada", "dari",
        "saya", "ini", "itu"
    }

    question_words = {
        word.lower()
        for word in re.findall(r"\w+", question)
        if len(word) > 2 and word.lower() not in stopwords
    }

    results = []

    for doc in documents:
        if str(doc["is_active"]).lower() != "true":
            continue

        document_words = {
            word.lower()
            for word in re.findall(r"\w+", doc["text"])
        }

        score = len(question_words & document_words)

        if score > 0:
            results.append((score, doc))

    results.sort(key=lambda item: item[0], reverse=True)

    return [doc for score, doc in results[:top_k]]
