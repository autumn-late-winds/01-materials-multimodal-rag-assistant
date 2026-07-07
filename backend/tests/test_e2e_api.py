from pathlib import Path

import fitz
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app


def _make_pdf(path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        (
            "Abstract\n"
            "This paper studies a nickel manganese cobalt oxide cathode material.\n"
            "Methods\n"
            "The material was synthesized by a hydrothermal method followed by annealing at 500 C.\n"
            "Figure 1. SEM image shows nanosheet morphology after annealing.\n"
            "Results\n"
            "The electrode delivered 152 mAh g-1 after 100 cycles.\n"
        ),
    )
    doc.save(path)
    doc.close()


def test_upload_index_query_returns_citation(tmp_path):
    settings = Settings(
        data_dir=tmp_path / "data",
        upload_dir=tmp_path / "data" / "uploads",
        figure_dir=tmp_path / "data" / "figures",
        metadata_path=tmp_path / "data" / "documents.json",
        local_index_path=tmp_path / "data" / "local_vector_index.json",
    )
    settings.ensure_dirs()
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)

    pdf_path = tmp_path / "synthetic_materials_paper.pdf"
    _make_pdf(pdf_path)

    with pdf_path.open("rb") as handle:
        upload = client.post(
            "/documents/upload",
            files={"files": ("synthetic_materials_paper.pdf", handle, "application/pdf")},
        )
    assert upload.status_code == 200
    document_id = upload.json()["documents"][0]["id"]

    indexed = client.post(f"/documents/{document_id}/index")
    assert indexed.status_code == 200
    indexed_doc = indexed.json()["document"]
    assert indexed_doc["status"] == "indexed"
    assert indexed_doc["chunk_count"] > 0

    response = client.post(
        "/chat/query",
        json={"question": "What synthesis method was used?", "document_ids": [document_id]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["evidence"]
    assert "[synthetic_materials_paper.pdf, p. 1]" in body["citations"]
    assert "[synthetic_materials_paper.pdf, p. 1]" in body["answer"]

    app.dependency_overrides.clear()
