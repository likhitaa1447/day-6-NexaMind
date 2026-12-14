from pydantic import BaseModel, Field
from fastapi import APIRouter

from app.services.rag_service import rag_service

router = APIRouter(prefix="/api/rag", tags=["rag"])


class RagQuery(BaseModel):
    query: str = Field(min_length=1)
    workspace_id: str = "default"
    top_k: int = 4


@router.post("/query")
def rag_query(request: RagQuery):
    from app.core.config import settings
    top_k = max(1, min(request.top_k, settings.top_k))
    query_vector = rag_service.retrieve(request.workspace_id, request.query)
    return {"results": query_vector[:top_k]}
