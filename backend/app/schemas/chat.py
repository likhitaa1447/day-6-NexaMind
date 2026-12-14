from pydantic import BaseModel, Field
from typing import Literal


class SourceCitation(BaseModel):
    document_id: str
    document_name: str
    page_number: int | None = None
    chunk_index: int
    score: float
    excerpt: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    conversation_id: str | None = None
    mode: Literal["general", "document", "hybrid"] = "hybrid"
    workspace_id: str = "default"


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    sources: list[SourceCitation] = []
    model: str
