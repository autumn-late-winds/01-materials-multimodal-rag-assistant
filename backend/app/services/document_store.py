import json
from pathlib import Path
from app.models.document import DocumentRecord, utc_now


class DocumentStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def list(self) -> list[DocumentRecord]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        return [DocumentRecord.model_validate(item) for item in raw]

    def get(self, document_id: str) -> DocumentRecord | None:
        return next((doc for doc in self.list() if doc.id == document_id), None)

    def upsert(self, record: DocumentRecord) -> DocumentRecord:
        docs = self.list()
        record.updated_at = utc_now()
        for idx, doc in enumerate(docs):
            if doc.id == record.id:
                docs[idx] = record
                break
        else:
            docs.append(record)
        self.path.write_text(
            json.dumps([doc.model_dump(mode="json") for doc in docs], indent=2),
            encoding="utf-8",
        )
        return record
