import os
import sys
import hashlib
import json
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from google import genai


SEPARATOR = "=" * 70
EMBEDDING_MODEL = "gemini-embedding-001"
CHUNK_SIZE = 700
CHUNK_OVERLAP = 100
TOP_K = 3
SUPPORTED_EXTENSIONS = {".txt", ".md", ".csv", ".json"}
RAG_CACHE_FILE = Path(__file__).resolve().parent / ".rag_cache.json"


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    text = " ".join(text.split())
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks


def load_documents(knowledge_dir: Path) -> list[tuple[str, str]]:
    if not knowledge_dir.exists():
        return []

    documents = []
    for path in sorted(knowledge_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                text = path.read_text(encoding="utf-8", errors="replace")
            if text.strip():
                relative_path = path.relative_to(knowledge_dir).as_posix()
                documents.append((relative_path, text))
    return documents


def build_chunks(documents: list[tuple[str, str]]) -> list[tuple[str, str]]:
    chunks = []
    for source, text in documents:
        for chunk in chunk_text(text):
            chunks.append((source, chunk))
    return chunks


def document_signature(documents: list[tuple[str, str]]) -> str:
    digest = hashlib.sha256()
    for source, text in documents:
        digest.update(source.encode("utf-8"))
        digest.update(b"\0")
        digest.update(text.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


def load_cached_embeddings(signature: str) -> tuple[list[tuple[str, str]], np.ndarray] | None:
    if not RAG_CACHE_FILE.exists():
        return None
    try:
        cache = json.loads(RAG_CACHE_FILE.read_text(encoding="utf-8"))
        if cache.get("signature") != signature:
            return None
        chunks = [(item["source"], item["text"]) for item in cache["chunks"]]
        vectors = np.array(cache["vectors"], dtype=np.float32)
        if len(chunks) != len(vectors):
            return None
        return chunks, vectors
    except (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError):
        return None


def save_cached_embeddings(
    signature: str,
    chunks: list[tuple[str, str]],
    vectors: np.ndarray,
) -> None:
    cache = {
        "signature": signature,
        "chunks": [
            {"source": source, "text": text}
            for source, text in chunks
        ],
        "vectors": vectors.tolist(),
    }
    RAG_CACHE_FILE.write_text(json.dumps(cache), encoding="utf-8")


def create_embeddings(
    client: genai.Client,
    chunks: list[tuple[str, str]],
) -> np.ndarray:
    vectors = []
    texts = [text for _, text in chunks]

    for start in range(0, len(texts), 100):
        batch = texts[start:start + 100]
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config={
                "task_type": "RETRIEVAL_DOCUMENT",
                "output_dimensionality": 768,
            },
        )
        vectors.extend([embedding.values for embedding in response.embeddings])

    matrix = np.array(vectors, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1
    return matrix / norms


def initialize_rag(client: genai.Client) -> tuple[list[tuple[str, str]], np.ndarray] | None:
    project_dir = Path(__file__).resolve().parent
    knowledge_dir = Path(os.getenv("RAG_KNOWLEDGE_DIR", project_dir / "knowledge"))
    documents = load_documents(knowledge_dir)
    if not documents:
        print(f"No RAG documents found in: {knowledge_dir}")
        print("Add .txt, .md, .csv, or .json files to that folder.")
        return None

    chunks = build_chunks(documents)
    if not chunks:
        print(f"No usable text found in: {knowledge_dir}")
        return None

    signature = document_signature(documents)
    cached = load_cached_embeddings(signature)
    if cached is not None:
        cached_chunks, vectors = cached
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1
        print(f"RAG ready: {len(cached_chunks)} chunks from {knowledge_dir}")
        return cached_chunks, vectors / norms

    try:
        vectors = create_embeddings(client, chunks)
        save_cached_embeddings(signature, chunks, vectors)
        print(f"RAG ready: {len(chunks)} chunks from {knowledge_dir}")
        return chunks, vectors
    except Exception as exc:
        print(f"RAG initialization failed: {exc}")
        return None


def retrieve_context(
    client: genai.Client,
    chunks: list[tuple[str, str]],
    vectors: np.ndarray,
    query: str,
    top_k: int = TOP_K,
) -> str:
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=query,
        config={
            "task_type": "RETRIEVAL_QUERY",
            "output_dimensionality": 768,
        },
    )
    query_vector = np.array(response.embeddings[0].values, dtype=np.float32)
    query_norm = np.linalg.norm(query_vector)
    if query_norm == 0:
        return ""
    query_vector = query_vector / query_norm

    scores = vectors @ query_vector
    count = min(top_k, len(chunks))
    ranked_indices = np.argsort(scores)[::-1][:count]

    context_parts = []
    for index in ranked_indices:
        score = float(scores[index])
        if score >= 0.25:
            source, text = chunks[index]
            context_parts.append(f"[Source: {source} | relevance: {score:.3f}]\n{text}")
    return "\n\n".join(context_parts)


def print_separator() -> None:
    print(SEPARATOR)


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("GEMINI_API_KEY is missing.")
        print("Add it to a .env file before running this chatbot.")
        return

    client = genai.Client(api_key=api_key)
    chat = client.chats.create(model="gemini-2.5-flash")
    rag = initialize_rag(client)

    print("VS CODE TERMINAL")
    print_separator()
    print("PYTHON AI CHATBOT")
    print_separator()

    try:
        name = input("Enter your name: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return

    name = name or "User"
    print()
    print(f"Welcome {name}!")
    print("Ask me anything. Type 'exit' to quit.")

    while True:
        print()
        try:
            prompt = input(f"{name}: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not prompt:
            continue
        if prompt.lower() in {"exit", "quit"}:
            break

        try:
            rag_prompt = prompt
            if rag is not None:
                chunks, vectors = rag
                try:
                    context = retrieve_context(client, chunks, vectors, prompt)
                    if context:
                        rag_prompt = (
                            "Answer the user's question using the retrieved context below. "
                            "If the context does not contain the answer, say that it is not "
                            "available in the knowledge base. Do not invent facts.\n\n"
                            f"Retrieved context:\n{context}\n\n"
                            f"User question:\n{prompt}"
                        )
                    else:
                        rag_prompt = (
                            "The knowledge base has no sufficiently relevant context for "
                            f"this question. Tell the user that, and answer only from the "
                            f"conversation if you can.\n\nUser question:\n{prompt}"
                        )
                except Exception as exc:
                    print()
                    print(f"AI: RAG retrieval error: {exc}")

            response = chat.send_message(rag_prompt)
            answer = response.text.strip() if response.text else "I could not generate a response."
        except Exception as exc:
            print()
            print(f"AI: Error: {exc}")
            continue

        print()
        print("AI:")
        print(answer)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"AI: Error: {exc}", file=sys.stderr)
