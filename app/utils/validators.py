"""Input validation helpers."""

import re
from pathlib import Path

from app.core.config import settings


_EMAIL_RE = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
_USERNAME_RE = re.compile(r"^[a-zA-Z0-9_-]{3,50}$")


def is_valid_email(email: str) -> bool:
    """Return True if *email* matches a basic RFC-5321 pattern."""
    return bool(_EMAIL_RE.match(email.strip()))


def is_valid_username(username: str) -> bool:
    """Alphanumeric + underscore/dash, 3–50 chars."""
    return bool(_USERNAME_RE.match(username))


def is_password_strong(password: str) -> bool:
    """Minimum 8 chars, at least one digit and one letter."""
    if len(password) < 8:
        return False
    has_letter = any(c.isalpha() for c in password)
    has_digit = any(c.isdigit() for c in password)
    return has_letter and has_digit


def is_allowed_extension(filename: str) -> bool:
    """Return True if the file's extension is in the configured allow-list."""
    ext = Path(filename).suffix.lstrip(".").lower()
    return ext in settings.allowed_extension_list


def is_within_size_limit(size_bytes: int) -> bool:
    """Return True if *size_bytes* does not exceed the configured limit."""
    return size_bytes <= settings.max_upload_size_bytes


def validate_upload(filename: str, size_bytes: int) -> tuple[bool, str]:
    """Combined upload validation.

    Returns:
        (ok, error_message) — error_message is empty when ok is True.
    """
    if not is_allowed_extension(filename):
        allowed = ", ".join(settings.allowed_extension_list)
        return False, f"File type not allowed. Permitted: {allowed}"
    if not is_within_size_limit(size_bytes):
        return False, f"File exceeds maximum size of {settings.max_upload_size_mb} MB"
    return True, ""
