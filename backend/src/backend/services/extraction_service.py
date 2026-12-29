from backend.services.storage_service import (
    materialize_stored_file,
)
import re

from pathlib import Path
from zipfile import ZipFile

import pymupdf

from docx import Document as WordDocument


MAX_EXTRACTED_CHARACTERS = 2_000_000
MAX_PDF_PAGES = 500
MAX_DOCX_UNCOMPRESSED_SIZE = 100 * 1024 * 1024


def clean_text(text: str) -> str:

    text = text.replace("\x00", "")

    text = text.replace("\r\n", "\n")

    text = re.sub(r"[ \t]+", " ", text)

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_pdf(file_path: Path) -> dict:

    pages = []
    total_characters = 0

    with pymupdf.open(file_path) as pdf:

        if pdf.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported"
            )

        if pdf.page_count > MAX_PDF_PAGES:
            raise ValueError(
                "PDF exceeds the maximum page limit"
            )

        page_count = pdf.page_count

        for page_number, page in enumerate(pdf, start=1):

            text = clean_text(
                page.get_text(sort=True)
            )

            total_characters += len(text)

            if total_characters > MAX_EXTRACTED_CHARACTERS:
                raise ValueError(
                    "Document exceeds the text extraction limit"
                )

            pages.append({
                "page_number": page_number,
                "text": text
            })

    full_text = "\n\n".join(
        page["text"] for page in pages
    )

    return {
        "text": full_text,
        "page_count": page_count,
        "pages": pages
    }


def extract_docx(file_path: Path) -> dict:

    with ZipFile(file_path) as archive:

        total_size = sum(
            item.file_size
            for item in archive.infolist()
        )

        if total_size > MAX_DOCX_UNCOMPRESSED_SIZE:
            raise ValueError(
                "DOCX exceeds the decompression limit"
            )

    document = WordDocument(file_path)

    sections = []

    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            sections.append(paragraph.text)

    for table in document.tables:

        for row in table.rows:

            row_text = " | ".join(
                cell.text for cell in row.cells
            )

            sections.append(row_text)

    full_text = clean_text(
        "\n\n".join(sections)
    )

    if len(full_text) > MAX_EXTRACTED_CHARACTERS:
        raise ValueError(
            "Document exceeds the text extraction limit"
        )

    return {
        "text": full_text,
        "page_count": None,
        "pages": []
    }


def extract_document(file_path: str) -> dict:

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            "Document file not found"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":
        result = extract_pdf(path)

    elif extension == ".docx":
        result = extract_docx(path)

    else:
        raise ValueError(
            "Unsupported document format"
        )

    if not result["text"].strip():
        raise ValueError(
            "No extractable text found in document"
        )

    return result
def extract_stored_document(
    storage_path: str,
    organization_id: int,
) -> dict:

    with materialize_stored_file(
        storage_path,
        organization_id,
    ) as file_path:

        return extract_document(
            str(file_path)
        )