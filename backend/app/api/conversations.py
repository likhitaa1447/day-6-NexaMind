from fastapi import APIRouter, HTTPException

from app.services.conversation_service import conversation_service

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.get("")
def list_conversations(workspace_id: str = "default"):
    return conversation_service.list_conversations(workspace_id)


@router.get("/{conversation_id}")
def get_conversation(conversation_id: str):
    conversation = conversation_service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation
