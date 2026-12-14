import numpy as np

from app.core.config import settings
from app.services.gemini_service import gemini_service


class EmbeddingService:
    def embed_documents(self, texts: list[str]) -> np.ndarray:
        if not gemini_service.client:
            raise RuntimeError("GEMINI_API_KEY is missing")
        vectors = []
        for start in range(0, len(texts), 100):
            response = gemini_service.client.models.embed_content(
                model=settings.embedding_model,
                contents=texts[start:start + 100],
                config={
                    "task_type": "RETRIEVAL_DOCUMENT",
                    "output_dimensionality": settings.embedding_dimensions,
                },
            )
            vectors.extend([item.values for item in response.embeddings])
        return self._normalize(np.asarray(vectors, dtype=np.float32))

    def embed_query(self, text: str) -> np.ndarray:
        if not gemini_service.client:
            raise RuntimeError("GEMINI_API_KEY is missing")
        response = gemini_service.client.models.embed_content(
            model=settings.embedding_model,
            contents=text,
            config={
                "task_type": "RETRIEVAL_QUERY",
                "output_dimensionality": settings.embedding_dimensions,
            },
        )
        return self._normalize(np.asarray([response.embeddings[0].values], dtype=np.float32))[0]

    @staticmethod
    def _normalize(matrix: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return matrix / norms


embedding_service = EmbeddingService()
