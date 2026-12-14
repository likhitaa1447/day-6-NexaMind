from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.gemini_service import gemini_service

router = APIRouter(prefix="/api/study", tags=["study"])


class StudyRequest(BaseModel):
    document_text: str = Field(min_length=1)
    count: int = Field(default=5, ge=1, le=20)


@router.post("/mcq")
def generate_mcq(request: StudyRequest):
    prompt = (
        f"Create {request.count} multiple-choice questions from this text. "
        "Return a numbered list with four options and clearly mark the answer.\n\n"
        f"{request.document_text}"
    )
    return {"content": gemini_service.generate(prompt)}


@router.post("/flashcards")
def generate_flashcards(request: StudyRequest):
    prompt = (
        f"Create {request.count} flashcards from this text. "
        "Use Q: and A: labels.\n\n"
        f"{request.document_text}"
    )
    return {"content": gemini_service.generate(prompt)}
