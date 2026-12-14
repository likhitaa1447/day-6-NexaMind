# NexaMind AI

NexaMind AI is a context-aware knowledge assistant with a React workspace and a FastAPI backend. It supports general Gemini conversations, grounded document chat, hybrid answers, persistent chat history, FAISS semantic retrieval, source citations, and study-tool generation.

## Features

- General AI conversations with Gemini
- Document chat for PDF, DOCX, TXT, MD, and CSV files
- Hybrid mode combining general knowledge with retrieved document context
- Gemini embeddings and workspace-specific FAISS indexes
- Page-aware PDF metadata and document source citations
- SQLite persistence for conversations, messages, documents, workspaces, and summaries
- Modular context management with token estimation and retrieval limits
- Responsive React interface with navigation and a contextual source panel
- MCQ and flashcard generation
- Command-line Gemini and Hugging Face demos retained in the project

## Technology Stack

**Frontend**

- React
- TypeScript
- Vite
- HTML5 and CSS3
- Lucide React icons

**Backend**

- Python 3.11+
- FastAPI
- Pydantic
- Google GenAI SDK
- SQLite
- NumPy
- FAISS
- PyPDF
- python-docx

## Project Structure

```text
backend/
  app/
    api/
    core/
    database/
    schemas/
    services/
    vectorstore/
    main.py
frontend/
  src/
    components/
    services/
    styles.css
    App.tsx
    main.tsx
main.py
requirements.txt
.env.example
```

## Prerequisites

- Python 3.11 or later
- Node.js 18 or later
- npm
- A Google Gemini API key

## Setup

### 1. Create and activate a virtual environment

```powershell
cd C:\Users\Admin\OneDrive\Desktop\llm
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Configure environment variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Add your credentials:

```dotenv
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash
EMBEDDING_MODEL=gemini-embedding-001
EMBEDDING_DIMENSIONS=768
CONTEXT_LIMIT=100000
CHUNK_SIZE=900
CHUNK_OVERLAP=120
TOP_K=4
MAX_UPLOAD_MB=20
```

Keep `.env` private. Never place API keys in frontend source code.

## Run NexaMind

Open two terminals.

### Terminal 1: FastAPI backend

```powershell
cd C:\Users\Admin\OneDrive\Desktop\llm\backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify the backend:

- Health: http://127.0.0.1:8000/api/health
- Interactive API docs: http://127.0.0.1:8000/docs

### Terminal 2: React frontend

```powershell
cd C:\Users\Admin\OneDrive\Desktop\llm\frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173.

For a production frontend build:

```powershell
npm run build
npm run preview
```

## Document RAG Workflow

1. Upload a PDF, DOCX, TXT, MD, or CSV file from the chat composer.
2. The backend validates and stores the file.
3. Text is cleaned and divided into configurable overlapping chunks.
4. Gemini creates embeddings for each chunk.
5. Chunks are indexed in a FAISS index associated with the workspace.
6. The query is embedded and matched against relevant chunks.
7. Recent conversation history and retrieved evidence are assembled into a context-limited prompt.
8. Gemini returns a grounded response and the UI displays source metadata.

Page numbers are preserved for PDF documents where extraction is available.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Backend health check |
| `POST` | `/api/chat` | Send a chat message |
| `POST` | `/api/chat/stream` | Send a chat request with server-sent events |
| `POST` | `/api/documents/upload` | Upload and index a document |
| `GET` | `/api/documents` | List workspace documents |
| `DELETE` | `/api/documents/{document_id}` | Delete an indexed document |
| `POST` | `/api/rag/query` | Retrieve relevant document chunks |
| `GET` | `/api/conversations` | List persisted conversations |
| `GET` | `/api/conversations/{conversation_id}` | Get a conversation and its messages |
| `POST` | `/api/study/mcq` | Generate MCQs from supplied text |
| `POST` | `/api/study/flashcards` | Generate flashcards from supplied text |

## Data Storage

SQLite data is created under `data/nexamind.sqlite3`. FAISS indexes and document metadata are stored under `data/faiss/`. Uploaded files are stored under `data/uploads/`.

Chat history persists after application restart. API keys and uploaded content should be handled according to local privacy and security requirements.

## Legacy Command-Line Demos

The original command-line examples remain available:

| Command | Description |
| --- | --- |
| `python main.py` | Interactive Gemini chat |
| `python gemini_sdk.py` | Gemini Interactions SDK demo |
| `python gemini_rest.py` | One-request Gemini REST demo |
| `python huggingface_demo.py` | Hugging Face Inference demo |

## Tests

Run the backend tests from the project root:

```powershell
cd C:\Users\Admin\OneDrive\Desktop\llm\backend
..\.venv\Scripts\python.exe -m pytest -q
```

## Troubleshooting

- `GEMINI_API_KEY is missing`: create `.env` from `.env.example` and set a valid key.
- `No module named app`: run Uvicorn from the `backend` directory.
- Frontend cannot reach the API: verify both servers are running and that the backend is on port `8000`.
- Upload fails: confirm the file type is supported and remains within `MAX_UPLOAD_MB`.
- Port already in use: stop the existing process or start Vite/FastAPI on another port.
