from fastapi import APIRouter, Depends
from app.config import Settings, get_settings
from app.schemas.api import ChatRequest, ChatResponse
from app.services.rag_pipeline import RagPipeline

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/query", response_model=ChatResponse)
def query(request: ChatRequest, settings: Settings = Depends(get_settings)) -> ChatResponse:
    return RagPipeline(settings).query(request.question, request.document_ids, request.top_k)
