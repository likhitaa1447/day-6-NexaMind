from app.services.document_processor import DocumentProcessor


def test_plain_text_is_chunked():
    processor = DocumentProcessor()
    chunks, page_count = processor.process("notes.txt", b"NexaMind is a grounded AI assistant.")

    assert page_count == 1
    assert len(chunks) == 1
    assert "NexaMind" in chunks[0].text
