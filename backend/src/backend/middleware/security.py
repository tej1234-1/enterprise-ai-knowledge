
from starlette.exceptions import HTTPException
from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse

from backend.core.config import APP_ENV, settings


CLOUD_UPLOAD_REQUEST_LIMIT = 6 * 1024 * 1024
REGULAR_REQUEST_LIMIT = 64 * 1024


class RequestTooLarge(Exception):
    pass


class SecurityMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        headers = Headers(scope=scope)

        is_upload = (
            path.rstrip("/") == "/api/v1/documents/upload"
            and scope["method"] == "POST"
        )

        if is_upload:
            max_size = (
                CLOUD_UPLOAD_REQUEST_LIMIT
                if APP_ENV == "cloud"
                else settings.max_upload_size + 1024 * 1024
            )
        else:
            max_size = REGULAR_REQUEST_LIMIT

        received_bytes = 0
        response_started = False

        async def secure_send(message):

            nonlocal response_started

            if message["type"] == "http.response.start":

                response_started = True

                response_headers = MutableHeaders(
                    scope=message
                )

                response_headers["X-Content-Type-Options"] = (
                    "nosniff"
                )

                response_headers["X-Frame-Options"] = "SAMEORIGIN"

                response_headers["Referrer-Policy"] = (
                    "no-referrer"
                )

                response_headers["Permissions-Policy"] = (
                    "camera=(), microphone=(), geolocation=()"
                )

                if path.startswith("/api/"):
                    response_headers["Cache-Control"] = (
                        "no-store"
                    )

                if APP_ENV == "cloud":
                    response_headers[
                        "Strict-Transport-Security"
                    ] = "max-age=31536000"

            await send(message)

        async def reject_request():

            response = JSONResponse(
                status_code=413,
                content={
                    "detail": "Request body is too large."
                },
            )

            await response(scope, receive, secure_send)

        content_length = headers.get("content-length")

        if content_length is not None:

            try:
                declared_size = int(content_length)

                if declared_size < 0:
                    raise ValueError

            except ValueError:

                response = JSONResponse(
                    status_code=400,
                    content={
                        "detail": "Invalid Content-Length."
                    },
                )

                await response(scope, receive, secure_send)
                return

            if declared_size > max_size:
                await reject_request()
                return

        async def limited_receive():

            nonlocal received_bytes

            message = await receive()

            if message["type"] == "http.request":

                received_bytes += len(
                    message.get("body", b"")
                )

                if received_bytes > max_size:
                    raise HTTPException(status_code=413, detail="Request body is too large.")

            return message

        try:

            await self.app(
                scope,
                limited_receive,
                secure_send,
            )

        except RequestTooLarge:

            if response_started:
                raise

            await reject_request()
