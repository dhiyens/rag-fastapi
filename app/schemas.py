from typing import Literal, List
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=2,
        max_length=500
    )
    mode: Literal["rag", "agentic"] = "rag"


class Citation(BaseModel):
    doc_id: str
    chunk_id: str
    doc_title: str
    section_title: str


class AskResponse(BaseModel):
    answer: str
    citations: List[Citation]
    trace_id: str
    mode: Literal["rag", "agentic"]
    confidence_label: Literal["high", "medium", "low"]
    reason_code: Literal[
        "answered",
        "no_relevant_context",
        "conflicting_sources"
    ]