
import logging
from urllib.parse import quote

import httpx
from fastapi import HTTPException

from backend.core.config import settings


logger = logging.getLogger(__name__)


def get_storage_headers() -> dict[str, str]:
    if not settings.SUPABASE_URL or not settings.SUPABASE_SECRET_KEY:
        raise HTTPException(
            status_code=503,
            detail="Cloud storage is not configured",
        )

    return {
        "apikey": settings.SUPABASE_SECRET_KEY,
    }


def get_object_url(object_path: str) -> str:
    bucket = quote(
        settings.SUPABASE_STORAGE_BUCKET,
        safe="",
    )

    path = quote(object_path, safe="/")

    return (
        f"{settings.SUPABASE_URL.rstrip('/')}"
        f"/storage/v1/object/{bucket}/{path}"
    )


def storage_request(
    method: str,
    url: str,
    **kwargs,
) -> httpx.Response:

    try:
        with httpx.Client(
            timeout=60.0,
            follow_redirects=False,
        ) as client:
            response = client.request(
                method,
                url,
                **kwargs,
            )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Cloud storage request timed out",
        ) from None

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Cloud storage is unavailable",
        ) from None

    if not response.is_success:
        logger.warning(
            "Cloud storage operation failed: %s %s",
            method,
            response.status_code,
        )

        raise HTTPException(
            status_code=502,
            detail="Cloud storage operation failed",
        )

    return response


def check_cloud_storage() -> dict:
    bucket = quote(
        settings.SUPABASE_STORAGE_BUCKET,
        safe="",
    )

    url = (
        f"{settings.SUPABASE_URL.rstrip('/')}"
        f"/storage/v1/bucket/{bucket}"
    )

    response = storage_request(
        "GET",
        url,
        headers=get_storage_headers(),
    )

    data = response.json()

    if data.get("public") is not False:
        raise HTTPException(
            status_code=503,
            detail="Document bucket must be private",
        )

    return {
        "status": "healthy",
        "provider": "supabase",
        "bucket": data.get("name"),
        "public": data.get("public"),
    }


def upload_cloud_file(
    object_path: str,
    file_data: bytes,
    content_type: str,
) -> str:

    if len(file_data) > settings.max_upload_size:
        raise HTTPException(
            status_code=413,
            detail="File exceeds maximum upload size",
        )

    headers = get_storage_headers()

    headers.update({
        "Content-Type": content_type,
        "x-upsert": "false",
    })

    storage_request(
        "POST",
        get_object_url(object_path),
        headers=headers,
        content=file_data,
    )

    return object_path


def download_cloud_file(object_path: str) -> bytes:
    response = storage_request(
        "GET",
        get_object_url(object_path),
        headers=get_storage_headers(),
    )

    return response.content


def delete_cloud_file(object_path: str) -> None:
    storage_request(
        "DELETE",
        get_object_url(object_path),
        headers=get_storage_headers(),
    )
