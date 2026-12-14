from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.rag_service import rag_service

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    workspace_id: str = "default",
):
    content = await file.read()
    try:
        return rag_service.index_document(workspace_id, file.filename or "document", content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("")
def list_documents(workspace_id: str = "default"):
    return rag_service.list_documents(workspace_id)


@router.delete("/{document_id}")
def delete_document(document_id: str, workspace_id: str = "default"):
    rag_service.delete_document(workspace_id, document_id)
    return {"deleted": document_id}
