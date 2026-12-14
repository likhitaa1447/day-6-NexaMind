from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.conversation_service import conversation_service
from app.services.gemini_service import gemini_service
from app.services.rag_service import rag_service

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    conversation_id = request.conversation_id
    if not conversation_id:
        conversation_id = conversation_service.create_conversation(
            request.workspace_id,
            request.message[:60],
            request.mode,
        )

    conversation_service.ensure_workspace(request.workspace_id)
    conversation_service.add_message(conversation_id, "user", request.message)
    recent = conversation_service.recent_messages(conversation_id)
    summary = conversation_service.summary(conversation_id)
    answer, sources, token_estimate = rag_service.answer(
        request.message,
        request.mode,
        request.workspace_id,
        recent,
        summary,
    )
    conversation_service.add_message(
        conversation_id,
        "assistant",
        answer,
        sources,
        token_estimate,
    )
    return ChatResponse(
        conversation_id=conversation_id,
        answer=answer,
        sources=sources,
        model="gemini-2.5-flash",
    )


@router.post("/chat/stream")
def chat_stream(request: ChatRequest) -> StreamingResponse:
    conversation_id = request.conversation_id or conversation_service.create_conversation(
        request.workspace_id,
        request.message[:60],
        request.mode,
    )
    conversation_service.ensure_workspace(request.workspace_id)
    conversation_service.add_message(conversation_id, "user", request.message)
    recent = conversation_service.recent_messages(conversation_id)
    summary = conversation_service.summary(conversation_id)
    answer, sources, token_estimate = rag_service.answer(
        request.message,
        request.mode,
        request.workspace_id,
        recent,
        summary,
    )

    def event_stream():
        import json
        for chunk in answer.split():
            yield f"data: {json.dumps({'type': 'token', 'text': chunk + ' '})}\n\n"
        yield f"data: {json.dumps({'type': 'done', 'conversation_id': conversation_id, 'sources': sources})}\n\n"

    conversation_service.add_message(
        conversation_id,
        "assistant",
        answer,
        sources,
        token_estimate,
    )
    return StreamingResponse(event_stream(), media_type="text/event-stream")
