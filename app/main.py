import hashlib
import uuid

from fastapi import FastAPI, HTTPException
from app.schemas import AskRequest, AskResponse
from app.services.rag_service import process_rag
from typing import Literal, Dict
from pydantic import BaseModel
from app.services.embedder import generate_embeddings
from app.services.vector_store import collection

app = FastAPI(
    title="RAG API",
    version="1.0.0",
    description="Local RAG API"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to RAG API"
    }


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    version: str
    components: Dict[str, str]


@app.get("/health", response_model=HealthResponse)
def health():

    components_status = {}

    # 1. Cek model embedding
    try:
        generate_embeddings(["health check"])
        components_status["embedding_model"] = "ok"
    except Exception:
        components_status["embedding_model"] = "failed"

    # 2. Cek koneksi ChromaDB
    try:
        collection.count()
        components_status["vector_db"] = "ok"
    except Exception:
        components_status["vector_db"] = "failed"

    # 3. Menentukan status sistem
    global_status = (
        "ok"
        if all(value == "ok" for value in components_status.values())
        else "degraded"
    )

    return HealthResponse(
        status=global_status,
        version="1.0.0",
        components=components_status
    )


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):

    question_hash = hashlib.sha256(
        request.question.encode("utf-8")
    ).hexdigest()[:12]

    print(f"Question Hash: {question_hash}")

    try:
        result = process_rag(request.question)

        return AskResponse(
            **result,
            mode=request.mode
        )

    except ConnectionError:
        raise HTTPException(
            status_code=503,
            detail={
                "reason_code": "retrieval_unavailable",
                "message": "Vector database tidak tersedia"
            }
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )