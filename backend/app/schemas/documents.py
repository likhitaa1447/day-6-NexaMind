from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: str
    name: str
    mime_type: str
    size_bytes: int
    page_count: int
    chunk_count: int
    created_at: str
