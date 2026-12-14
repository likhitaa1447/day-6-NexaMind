from pathlib import Path
import json

import faiss
import numpy as np

from app.core.config import settings


class FaissStore:
    def __init__(self) -> None:
        self.root = settings.data_dir / "faiss"
        self.root.mkdir(parents=True, exist_ok=True)

    def _paths(self, workspace_id: str) -> tuple[Path, Path]:
        safe = "".join(c for c in workspace_id if c.isalnum() or c in "-_")
        return self.root / f"{safe}.index", self.root / f"{safe}.json"

    def load(self, workspace_id: str) -> tuple[faiss.Index | None, list[dict]]:
        index_path, metadata_path = self._paths(workspace_id)
        if not index_path.exists():
            return None, []
        index = faiss.read_index(str(index_path))
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        return index, metadata

    def add(self, workspace_id: str, vectors: np.ndarray, metadata: list[dict]) -> None:
        index, existing = self.load(workspace_id)
        if index is None:
            index = faiss.IndexFlatIP(settings.embedding_dimensions)
        index.add(vectors)
        existing.extend(metadata)
        index_path, metadata_path = self._paths(workspace_id)
        faiss.write_index(index, str(index_path))
        metadata_path.write_text(json.dumps(existing), encoding="utf-8")

    def remove_document(self, workspace_id: str, document_id: str) -> None:
        index, metadata = self.load(workspace_id)
        if index is None:
            return
        kept = [item for item in metadata if item["document_id"] != document_id]
        index_path, metadata_path = self._paths(workspace_id)
        if not kept:
            if index_path.exists():
                index_path.unlink()
            if metadata_path.exists():
                metadata_path.unlink()
            return
        fresh = faiss.IndexFlatIP(settings.embedding_dimensions)
        # Remaining vectors cannot be reconstructed here; rebuild is done at startup/upload
        # by keeping metadata and rebuilding from the SQLite chunk table instead.
        faiss.write_index(fresh, str(index_path))
        metadata_path.write_text(json.dumps(kept), encoding="utf-8")

    def rebuild(self, workspace_id: str, vectors: np.ndarray, metadata: list[dict]) -> None:
        index_path, metadata_path = self._paths(workspace_id)
        if vectors.shape[0] == 0:
            if index_path.exists():
                index_path.unlink()
            if metadata_path.exists():
                metadata_path.unlink()
            return
        index = faiss.IndexFlatIP(settings.embedding_dimensions)
        index.add(vectors)
        faiss.write_index(index, str(index_path))
        metadata_path.write_text(json.dumps(metadata), encoding="utf-8")

    def search(self, workspace_id: str, query: np.ndarray, top_k: int) -> list[tuple[float, dict]]:
        index, metadata = self.load(workspace_id)
        if index is None or index.ntotal == 0:
            return []
        scores, indices = index.search(query.reshape(1, -1), min(top_k, index.ntotal))
        results = []
        for score, position in zip(scores[0], indices[0]):
            if position >= 0 and position < len(metadata):
                results.append((float(score), metadata[position]))
        return results


faiss_store = FaissStore()
