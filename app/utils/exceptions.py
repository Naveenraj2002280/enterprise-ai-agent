"""Custom application exceptions."""

from fastapi import HTTPException, status


class AppException(Exception):
    """Base application exception."""

    def __init__(self, message: str, status_code: int = 500) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


# ---------------------------------------------------------------------------
# HTTP-friendly shortcuts
# ---------------------------------------------------------------------------

class NotFoundException(AppException):
    def __init__(self, resource: str = "Resource") -> None:
        super().__init__(f"{resource} not found", status_code=404)


class UnauthorizedException(AppException):
    def __init__(self, detail: str = "Not authenticated") -> None:
        super().__init__(detail, status_code=401)


class ForbiddenException(AppException):
    def __init__(self, detail: str = "Insufficient permissions") -> None:
        super().__init__(detail, status_code=403)


class ConflictException(AppException):
    def __init__(self, resource: str = "Resource") -> None:
        super().__init__(f"{resource} already exists", status_code=409)


class ValidationException(AppException):
    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=422)


class StorageException(AppException):
    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=500)


class LLMException(AppException):
    def __init__(self, detail: str) -> None:
        super().__init__(f"LLM error: {detail}", status_code=502)


class EmbeddingException(AppException):
    def __init__(self, detail: str) -> None:
        super().__init__(f"Embedding error: {detail}", status_code=502)


# ---------------------------------------------------------------------------
# FastAPI HTTPException helpers
# ---------------------------------------------------------------------------

def http_401(detail: str = "Not authenticated") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def http_403(detail: str = "Forbidden") -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


def http_404(detail: str = "Not found") -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
