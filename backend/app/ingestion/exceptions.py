from fastapi import status


class ImportStagingError(Exception):
    """Base error mapped cleanly to structured HTTP { detail: str } responses."""

    status_code: int = status.HTTP_422_UNPROCESSABLE_CONTENT

    def __init__(self, detail: str, status_code: int | None = None) -> None:
        super().__init__(detail)
        self.detail = detail
        if status_code is not None:
            self.status_code = status_code


class ImportBadRequestError(ImportStagingError):
    status_code = status.HTTP_400_BAD_REQUEST


class ImportNotFoundError(ImportStagingError):
    status_code = status.HTTP_404_NOT_FOUND


class ImportExpiredError(ImportStagingError):
    status_code = status.HTTP_410_GONE


class ImportTooLargeError(ImportStagingError):
    status_code = status.HTTP_413_CONTENT_TOO_LARGE


class ImportUnsupportedMediaError(ImportStagingError):
    status_code = status.HTTP_415_UNSUPPORTED_MEDIA_TYPE


class ImportValidationError(ImportStagingError):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
