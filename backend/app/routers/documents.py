from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from app.config import Settings, get_settings
from app.schemas.api import IndexResponse, SummaryResponse, UploadResponse
from app.services.document_store import DocumentStore
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/documents", tags=["documents"])


def ingestion(settings: Settings = Depends(get_settings)) -> IngestionService:
    return IngestionService(settings)


def document_store(settings: Settings = Depends(get_settings)) -> DocumentStore:
    return DocumentStore(settings.metadata_path)


@router.post("/upload", response_model=UploadResponse)
async def upload_documents(
    files: list[UploadFile] = File(...),
    service: IngestionService = Depends(ingestion),
) -> UploadResponse:
    pdfs = [file for file in files if (file.filename or "").lower().endswith(".pdf")]
    if not pdfs:
        raise HTTPException(status_code=400, detail="Please upload at least one PDF file.")
    return UploadResponse(documents=await service.save_uploads(pdfs))


@router.get("")
def list_documents(store: DocumentStore = Depends(document_store)):
    return store.list()


@router.post("/{document_id}/index", response_model=IndexResponse)
def index_document(document_id: str, service: IngestionService = Depends(ingestion)) -> IndexResponse:
    try:
        record = service.index_document(document_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    message = "Indexed successfully." if record.status == "indexed" else f"Indexing failed: {record.error}"
    return IndexResponse(document=record, message=message)


@router.get("/{document_id}/summary", response_model=SummaryResponse)
def document_summary(document_id: str, store: DocumentStore = Depends(document_store)) -> SummaryResponse:
    record = store.get(document_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")
    if record.summary is None:
        raise HTTPException(status_code=409, detail="Document is not indexed yet")
    return SummaryResponse(document_id=document_id, summary=record.summary)
