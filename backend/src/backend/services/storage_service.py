import re
from contextlib import contextmanager
from tempfile import TemporaryDirectory
import logging

from io import BytesIO
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile, BadZipFile

from fastapi import UploadFile, HTTPException

from backend.core.config import APP_ENV, settings

from backend.services.cloud_storage_service import (
    upload_cloud_file,
    download_cloud_file,
    delete_cloud_file,
)


from backend.services.quota_service import (
    CLOUD_MAX_UPLOAD_SIZE_MB,
)


logger = logging.getLogger(__name__)


ALLOWED_FILE_TYPES = {
    ".pdf": "application/pdf",
    ".docx": (
        "application/vnd.openxmlformats-"
        "officedocument.wordprocessingml.document"
    ),
}


def validate_file(
    file_data: bytes,
    extension: str,
) -> None:

    if not file_data:
        raise HTTPException(
            status_code=400,
            detail="Empty files are not allowed",
        )

    if extension == ".pdf":

        if not file_data.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file",
            )

    elif extension == ".docx":

        try:
            with ZipFile(BytesIO(file_data)) as archive:

                names = archive.namelist()

                if (
                    "word/document.xml" not in names
                    or "[Content_Types].xml" not in names
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid DOCX file",
                    )

                uncompressed_size = sum(
                    item.file_size
                    for item in archive.infolist()
                )

                if uncompressed_size > 100 * 1024 * 1024:
                    raise HTTPException(
                        status_code=400,
                        detail="DOCX expanded size is too large",
                    )

        except BadZipFile:
            raise HTTPException(
                status_code=400,
                detail="Invalid DOCX file",
            ) from None


def save_uploaded_file(
    file: UploadFile,
    organization_id: int,
) -> dict:

    original_filename = Path(
        (file.filename or "").replace("\\", "/")
    ).name

    extension = Path(
        original_filename
    ).suffix.lower()

    if extension not in ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported",
        )

    if len(original_filename) > 255:
        raise HTTPException(
            status_code=400,
            detail="Filename is too long",
        )

    # Apply environment-specific upload limits.

    max_upload_size = settings.max_upload_size

    if APP_ENV == "cloud":
        max_upload_size = min(
            max_upload_size,
            CLOUD_MAX_UPLOAD_SIZE_MB * 1024 * 1024,
        )

    file_data = file.file.read(
        max_upload_size + 1
    )

    file_size = len(file_data)

    if file_size > max_upload_size:
        raise HTTPException(
            status_code=413,
            detail=(
                "File exceeds maximum upload size of "
                f"{max_upload_size / (1024 * 1024):g} MB"
            ),
        )

    validate_file(
        file_data,
        extension,
    )

    unique_filename = (
        f"{uuid4().hex}{extension}"
    )

    content_type = ALLOWED_FILE_TYPES[extension]

    if APP_ENV == "cloud":

        object_path = (
            f"{organization_id}/{unique_filename}"
        )

        storage_path = upload_cloud_file(
            object_path=object_path,
            file_data=file_data,
            content_type=content_type,
        )

    else:

        organization_folder = (
            settings.upload_path
            / str(organization_id)
        )

        organization_folder.mkdir(
            parents=True,
            exist_ok=True,
        )

        destination = (
            organization_folder
            / unique_filename
        )

        created = False

        try:
            with destination.open("xb") as output_file:
                created = True
                output_file.write(file_data)

        except Exception:
            if created:
                destination.unlink(missing_ok=True)
            raise

        storage_path = str(destination)

    return {
        "filename": original_filename,
        "storage_path": storage_path,
        "content_type": content_type,
        "file_size": file_size,
    }


def validate_cloud_object_path(
    storage_path: str,
    organization_id: int,
) -> str:

    parts = storage_path.split("/")

    if (
        len(parts) != 2
        or parts[0] != str(organization_id)
        or not parts[1]
        or parts[1] in {".", ".."}
        or "\\" in parts[1]
    ):
        raise HTTPException(
            status_code=404,
            detail="Document file not found",
        )

    return storage_path


def remove_stored_file(
    storage_path: str,
    organization_id: int,
) -> None:

    if APP_ENV == "cloud":

        object_path = validate_cloud_object_path(
            storage_path,
            organization_id,
        )

        delete_cloud_file(object_path)

    else:

        file_path = Path(storage_path).resolve()

        organization_folder = (
            settings.upload_path
            / str(organization_id)
        ).resolve()

        if not file_path.is_relative_to(
            organization_folder
        ):
            raise HTTPException(
                status_code=404,
                detail="Document file not found",
            )

        file_path.unlink(missing_ok=True)

@contextmanager
def materialize_stored_file(
    storage_path: str,
    organization_id: int,
):

    if APP_ENV == "cloud":

        object_path = validate_cloud_object_path(
            storage_path,
            organization_id,
        )

        filename = object_path.split("/")[-1]

        if not re.fullmatch(
            r"[a-f0-9]{32}\.(pdf|docx)",
            filename,
        ):
            raise HTTPException(
                status_code=404,
                detail="Invalid document storage path",
            )

        file_data = download_cloud_file(
            object_path
        )

        if not file_data:
            raise HTTPException(
                status_code=422,
                detail="Stored document is empty",
            )

        if len(file_data) > settings.max_upload_size:
            raise HTTPException(
                status_code=413,
                detail="Stored document exceeds size limit",
            )

        extension = Path(filename).suffix.lower()

        validate_file(
            file_data,
            extension,
        )

        with TemporaryDirectory(
            prefix="knowledge_ai_"
        ) as temporary_folder:

            temporary_path = (
                Path(temporary_folder) / filename
            )

            temporary_path.write_bytes(file_data)

            yield temporary_path

    else:

        file_path = Path(storage_path).resolve()

        organization_folder = (
            settings.upload_path
            / str(organization_id)
        ).resolve()

        if not file_path.is_relative_to(
            organization_folder
        ):
            raise HTTPException(
                status_code=404,
                detail="Document file not found",
            )

        if not file_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="Document file not found",
            )

        yield file_path
