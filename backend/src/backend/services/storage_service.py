from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile, BadZipFile

from fastapi import UploadFile, HTTPException

from backend.core.config import settings


ALLOWED_FILE_TYPES = {
    ".pdf": "application/pdf",
    ".docx": (
        "application/vnd.openxmlformats-"
        "officedocument.wordprocessingml.document"
    )
}


def save_uploaded_file(
    file: UploadFile,
    organization_id: int
) -> dict:

    original_filename = Path(
        file.filename or ""
    ).name

    extension = Path(
        original_filename
    ).suffix.lower()

    if extension not in ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported"
        )

    if len(original_filename) > 255:
        raise HTTPException(
            status_code=400,
            detail="Filename is too long"
        )

    organization_folder = (
        settings.upload_path / str(organization_id)
    )

    organization_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    unique_filename = f"{uuid4().hex}{extension}"

    destination = organization_folder / unique_filename

    file_size = 0

    try:
        with destination.open("xb") as output_file:

            while chunk := file.file.read(1024 * 1024):

                file_size += len(chunk)

                if file_size > settings.max_upload_size:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds maximum upload size"
                    )

                output_file.write(chunk)

        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Empty files are not allowed"
            )

        if extension == ".pdf":
            with destination.open("rb") as saved_file:
                if saved_file.read(5) != b"%PDF-":
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid PDF file"
                    )

        if extension == ".docx":
            try:
                with ZipFile(destination) as archive:
                    names = archive.namelist()

                    if (
                        "word/document.xml" not in names
                        or "[Content_Types].xml" not in names
                    ):
                        raise HTTPException(
                            status_code=400,
                            detail="Invalid DOCX file"
                        )

            except BadZipFile:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid DOCX file"
                )

    except Exception:
        destination.unlink(missing_ok=True)
        raise

    return {
        "filename": original_filename,
        "storage_path": str(destination),
        "content_type": ALLOWED_FILE_TYPES[extension],
        "file_size": file_size
    }