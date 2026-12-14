import hashlib
import uuid
import numpy as np

from app.core.config import settings
from app.core.context_manager import ContextManager
from app.database.models import database
from app.services.document_processor import document_processor
from app.services.embedding_service import embedding_service
from app.services.gemini_service import gemini_service
from app.vectorstore.faiss_store import faiss_store


class RagService:
    def __init__(self) -> None:
        self.context_manager = ContextManager(settings.context_limit)

    def index_document(self, workspace_id: str, file_name: str, content: bytes) -> dict:
        chunks, page_count = document_processor.process(file_name, content)
        if not chunks:
            raise ValueError("The document contains no extractable text")

        content_hash = hashlib.sha256(content).hexdigest()
        with database.connect() as connection:
            existing = connection.execute(
                "SELECT id FROM documents WHERE content_hash = ?", (content_hash,)
            ).fetchone()
        if existing:
            return {
                "id": existing["id"],
                "name": file_name,
                "mime_type": "application/octet-stream",
                "size_bytes": len(content),
                "page_count": page_count,
                "chunk_count": len(chunks),
                "created_at": "",
            }

        vectors = embedding_service.embed_documents([chunk.text for chunk in chunks])
        document_id = str(uuid.uuid4())
        mime_type = "text/plain"
        if file_name.lower().endswith(".pdf"):
            mime_type = "application/pdf"
        elif file_name.lower().endswith(".docx"):
            mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

        with database.connect() as connection:
            connection.execute(
                "INSERT INTO documents(id, workspace_id, name, mime_type, size_bytes, page_count, chunk_count, content_hash) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (document_id, workspace_id, file_name, mime_type, len(content), page_count, len(chunks), content_hash),
            )
            metadata = []
            for chunk in chunks:
                chunk_id = str(uuid.uuid4())
                connection.execute(
                    "INSERT INTO chunks(id, document_id, workspace_id, text, page_number, chunk_index, content_hash) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (chunk_id, document_id, workspace_id, chunk.text, chunk.page_number, chunk.chunk_index, content_hash),
                )
                metadata.append({
                    "document_id": document_id,
                    "document_name": file_name,
                    "page_number": chunk.page_number,
                    "chunk_index": chunk.chunk_index,
                    "text": chunk.text,
                })

        faiss_store.add(workspace_id, vectors, metadata)
        return self.get_document(document_id)

    def list_documents(self, workspace_id: str) -> list[dict]:
        with database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM documents WHERE workspace_id = ? ORDER BY created_at DESC",
                (workspace_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_document(self, document_id: str) -> dict:
        with database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM documents WHERE id = ?", (document_id,)
            ).fetchone()
        if not row:
            raise KeyError("Document not found")
        return dict(row)

    def delete_document(self, workspace_id: str, document_id: str) -> None:
        with database.connect() as connection:
            connection.execute("DELETE FROM chunks WHERE document_id = ?", (document_id,))
            connection.execute(
                "DELETE FROM documents WHERE id = ? AND workspace_id = ?",
                (document_id, workspace_id),
            )
        self.rebuild_workspace(workspace_id)

    def rebuild_workspace(self, workspace_id: str) -> None:
        with database.connect() as connection:
            rows = connection.execute(
                "SELECT c.text, c.page_number, c.chunk_index, c.document_id, d.name "
                "FROM chunks c JOIN documents d ON d.id = c.document_id "
                "WHERE c.workspace_id = ?",
                (workspace_id,),
            ).fetchall()
        if not rows:
            faiss_store.rebuild(
                workspace_id,
                np.empty((0, settings.embedding_dimensions), dtype="float32"),
                [],
            )
            return
        vectors = embedding_service.embed_documents([row["text"] for row in rows])
        metadata = [{
            "document_id": row["document_id"],
            "document_name": row["name"],
            "page_number": row["page_number"],
            "chunk_index": row["chunk_index"],
            "text": row["text"],
        } for row in rows]
        faiss_store.rebuild(workspace_id, vectors, metadata)

    def retrieve(self, workspace_id: str, query: str) -> list[dict]:
        query_vector = embedding_service.embed_query(query)
        hits = faiss_store.search(workspace_id, query_vector, settings.top_k)
        results = []
        for score, metadata in hits:
            if score >= 0.25:
                results.append({**metadata, "score": score})
        return results

    def answer(
        self,
        prompt: str,
        mode: str,
        workspace_id: str,
        recent_messages: list[tuple[str, str]],
        summary: str | None,
    ) -> tuple[str, list[dict], int]:
        sources = []
        retrieved = []
        if mode in {"document", "hybrid"}:
            retrieved = self.retrieve(workspace_id, prompt)

        system_instruction = (
            "You are NexaMind AI, a precise context-aware knowledge assistant. "
            "Use retrieved document context as evidence. If context is insufficient, "
            "clearly distinguish general knowledge from document evidence and never fabricate citations."
        )
        if mode == "general":
            system_instruction = "You are NexaMind AI, a helpful general knowledge assistant."

        context = self.context_manager.build(
            system_instruction=system_instruction,
            recent_messages=recent_messages,
            retrieved_chunks=retrieved,
            current_question=prompt,
            summary=summary,
        )
        answer = gemini_service.generate(context.prompt)
        if not isinstance(answer, str):
            raise RuntimeError("Unexpected Gemini response")
        sources = [{
            "document_id": item["document_id"],
            "document_name": item["document_name"],
            "page_number": item.get("page_number"),
            "chunk_index": item["chunk_index"],
            "score": item["score"],
            "excerpt": item["text"][:300],
        } for item in retrieved]
        return answer, sources, context.estimated_tokens


rag_service = RagService()
