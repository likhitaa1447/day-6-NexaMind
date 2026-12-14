import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.chat import router as chat_router
from app.api.conversations import router as conversations_router
from app.api.documents import router as documents_router
from app.api.rag import router as rag_router
from app.api.study import router as study_router
from app.database.models import database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("nexamind")

app = FastAPI(title="NexaMind AI", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(documents_router)
app.include_router(rag_router)
app.include_router(conversations_router)
app.include_router(study_router)


@app.on_event("startup")
def startup() -> None:
    database.initialize()
    logger.info("NexaMind database initialized")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "service": "NexaMind AI"}
