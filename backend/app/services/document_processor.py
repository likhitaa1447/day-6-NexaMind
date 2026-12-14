import hashlib
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from app.core.config import settings


class DocumentChunk:
    def __init__(self, text: str, page_number: int | None, chunk_index: int) -> None:
        self.text = text
        self.page_number = page_number
        self.chunk_index = chunk_index


class DocumentProcessor:
    def process(self, file_name: str, content: bytes) -> tuple[list[DocumentChunk], int]:
        suffix = Path(file_name).suffix.lower()
        if suffix not in {".pdf", ".docx", ".txt", ".md", ".csv"}:
            raise ValueError("Unsupported file format")
        if len(content) > settings.max_upload_mb * 1024 * 1024:
            raise ValueError("File exceeds the configured upload limit")

        upload_dir = settings.data_dir / "uploads"
        upload_dir.mkdir(parents=True, exist_ok=True)
        file_hash = hashlib.sha256(content).hexdigest()
        stored_path = upload_dir / f"{file_hash}{suffix}"
        if not stored_path.exists():
            stored_path.write_bytes(content)

        if suffix == ".pdf":
            chunks, page_count = self._process_pdf(stored_path)
        elif suffix == ".docx":
            chunks, page_count = self._process_docx(stored_path)
        else:
            text = content.decode("utf-8", errors="replace")
            chunks, page_count = self._process_text(text)
        return chunks, page_count

    def _process_pdf(self, path: Path) -> tuple[list[DocumentChunk], int]:
        reader = PdfReader(str(path))
        page_count = len(reader.pages)
        chunks = []
        index = 0
        for page_number, page in enumerate(reader.pages, start=1):
            text = " ".join((page.extract_text() or "").split())
            page_chunks = self._chunk_page(text, page_number, index)
            chunks.extend(page_chunks)
            index += len(page_chunks)
        return chunks, page_count

    def _process_docx(self, path: Path) -> tuple[list[DocumentChunk], int]:
        document = Document(str(path))
        text = " ".join(" ".join(paragraph.text.split()) for paragraph in document.paragraphs)
        chunks, _ = self._process_text(text)
        return chunks, 1

    def _process_text(self, text: str) -> tuple[list[DocumentChunk], int]:
        text = " ".join(text.split())
        if not text:
            return [], 1
        chunks = []
        index = 0
        start = 0
        while start < len(text):
            end = min(start + settings.chunk_size, len(text))
            chunks.append(DocumentChunk(text[start:end], None, index))
            index += 1
            if end == len(text):
                break
            start = end - settings.chunk_overlap
        return chunks, 1

    def _chunk_page(self, text: str, page_number: int, start_index: int) -> list[DocumentChunk]:
        if not text:
            return []
        chunks = []
        index = start_index
        start = 0
        while start < len(text):
            end = min(start + settings.chunk_size, len(text))
            chunks.append(DocumentChunk(text[start:end], page_number, index))
            index += 1
            if end == len(text):
                break
            start = end - settings.chunk_overlap
        return chunks


document_processor = DocumentProcessor()
