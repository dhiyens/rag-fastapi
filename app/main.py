import hashlib
import uuid

from fastapi import FastAPI, HTTPException
from app.schemas import AskRequest, AskResponse
from services.rag_service import process_rag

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


@app.get("/health")
def health():
    return {
        "status": "ok",
        "version": "1.0.0",
        "components": {
            "embedding_model": "ok",
            "vector_db": "ok"
        }
    }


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