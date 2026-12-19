from collections.abc import Callable

from fastapi import status
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.config import Settings
from app.ingestion.exceptions import ImportBadRequestError, ImportTooLargeError
from app.schemas.common import ErrorResponse


class BoundedUploadBodyMiddleware:
    """Enforce raw request-body limits on upload routes before multipart spooling."""

    def __init__(
        self,
        app: ASGIApp,
        *,
        settings_provider: Callable[[], Settings],
    ) -> None:
        self.app = app
        self._settings_provider = settings_provider

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("method") != "POST":
            await self.app(scope, receive, send)
            return

        settings = self._settings_provider()
        upload_path = f"{settings.api_v1_prefix}/imports/upload"
        if scope.get("path") != upload_path:
            await self.app(scope, receive, send)
            return

        max_body_bytes = (
            settings.import_max_upload_bytes + settings.import_multipart_overhead_bytes
        )

        content_length_raw: bytes | None = None
        for header_name, header_val in scope.get("headers", ()):
            if header_name.lower() == b"content-length":
                content_length_raw = header_val
                break

        if content_length_raw is not None:
            try:
                declared_length = int(content_length_raw.decode("ascii").strip())
            except (UnicodeDecodeError, ValueError):
                response = JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content=ErrorResponse(
                        detail="Invalid Content-Length header."
                    ).model_dump(),
                )
                await response(scope, receive, send)
                return

            if declared_length < 0:
                response = JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content=ErrorResponse(
                        detail="Invalid Content-Length header."
                    ).model_dump(),
                )
                await response(scope, receive, send)
                return

            if declared_length > max_body_bytes:
                response = JSONResponse(
                    status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                    content=ErrorResponse(
                        detail=(
                            f"Request body exceeds maximum allowed size ({max_body_bytes} bytes)."
                        )
                    ).model_dump(),
                )
                await response(scope, receive, send)
                return

        bytes_received = 0
        response_started = False
        limit_exceeded_detail: str | None = None

        async def bounded_receive() -> Message:
            nonlocal bytes_received, limit_exceeded_detail
            message = await receive()
            if message["type"] == "http.request":
                body = message.get("body", b"")
                bytes_received += len(body)
                if bytes_received > max_body_bytes:
                    limit_exceeded_detail = (
                        f"Request body exceeds maximum allowed size ({max_body_bytes} bytes)."
                    )
                    raise ImportTooLargeError(limit_exceeded_detail)
            return message

        async def tracked_send(message: Message) -> None:
            nonlocal response_started
            # FastAPI turns request.form() stream exceptions into HTTP 400; suppress that and emit 413 cleanly.
            if limit_exceeded_detail is not None:
                return
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, bounded_receive, tracked_send)
        except (ImportTooLargeError, ImportBadRequestError) as exc:
            if response_started:
                raise
            response = JSONResponse(
                status_code=exc.status_code,
                content=ErrorResponse(detail=exc.detail).model_dump(),
            )
            await response(scope, receive, send)
            return

        if limit_exceeded_detail is not None and not response_started:
            response = JSONResponse(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                content=ErrorResponse(detail=limit_exceeded_detail).model_dump(),
            )
            await response(scope, receive, send)
