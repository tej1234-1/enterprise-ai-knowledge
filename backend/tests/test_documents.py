
import fitz
from docx import Document
from fastapi.testclient import TestClient

from backend.main import app
from backend.services.extraction_service import clean_text


client = TestClient(app)

DOCUMENTS_URL = "/api/v1/documents"


def test_clean_text_preserves_content():
    result = clean_text("Enterprise AI Knowledge Base")

    assert result == "Enterprise AI Knowledge Base"


def test_clean_text_removes_outer_whitespace():
    result = clean_text("   Company policy   ")

    assert result == "Company policy"


def test_clean_text_handles_empty_string():
    assert clean_text("") == ""


def test_clean_text_handles_whitespace_only():
    assert clean_text("   \n\t   ") == ""


def test_clean_text_preserves_words():
    result = clean_text("Company\nsecurity\npolicy")

    assert "Company" in result
    assert "security" in result
    assert "policy" in result


def test_pdf_creation_and_text_extraction(tmp_path):
    file_path = tmp_path / "test_document.pdf"

    with fitz.open() as document:
        page = document.new_page()
        page.insert_text(
            (72, 72),
            "Enterprise knowledge management",
        )
        document.save(str(file_path))

    with fitz.open(str(file_path)) as document:
        assert len(document) == 1
        assert "Enterprise knowledge management" in (
            document[0].get_text()
        )


def test_docx_creation_and_text_extraction(tmp_path):
    file_path = tmp_path / "test_document.docx"

    document = Document()
    document.add_paragraph("Company security policy")
    document.save(str(file_path))

    loaded_document = Document(str(file_path))

    assert loaded_document.paragraphs[0].text == (
        "Company security policy"
    )


def test_document_upload_requires_authentication():
    response = client.post(
        f"{DOCUMENTS_URL}/upload",
        files={
            "file": (
                "test.pdf",
                b"%PDF-1.4 test",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 401


def test_document_text_requires_authentication():
    response = client.get(
        f"{DOCUMENTS_URL}/999999/text"
    )

    assert response.status_code == 401


def test_document_file_requires_authentication():
    response = client.get(
        f"{DOCUMENTS_URL}/999999/file"
    )

    assert response.status_code == 401


def test_document_chunks_require_authentication():
    response = client.get(
        f"{DOCUMENTS_URL}/999999/chunks"
    )

    assert response.status_code == 401


def test_embedding_status_requires_authentication():
    response = client.get(
        f"{DOCUMENTS_URL}/999999/embedding-status"
    )

    assert response.status_code == 401


def test_document_processing_requires_authentication():
    response = client.post(
        f"{DOCUMENTS_URL}/999999/process"
    )

    assert response.status_code == 401


def test_document_deletion_requires_authentication():
    response = client.delete(
        f"{DOCUMENTS_URL}/999999"
    )

    assert response.status_code == 401


def test_document_chunking_requires_authentication():
    response = client.post(
        f"{DOCUMENTS_URL}/999999/chunk"
    )

    assert response.status_code == 401


def test_document_embedding_requires_authentication():
    response = client.post(
        f"{DOCUMENTS_URL}/999999/embed"
    )

    assert response.status_code == 401
