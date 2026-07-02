"""General-purpose utility helpers."""

import hashlib
import mimetypes
import os
import uuid
from pathlib import Path


def generate_uuid() -> str:
    """Return a new UUID4 string."""
    return str(uuid.uuid4())


def hash_file(path: str | Path, algorithm: str = "sha256") -> str:
    """Return hex digest of a file's content.

    Args:
        path: Absolute or relative path to the file.
        algorithm: Hash algorithm name (sha256, md5, …).
    """
    h = hashlib.new(algorithm)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_bytes(data: bytes, algorithm: str = "sha256") -> str:
    """Return hex digest of raw bytes."""
    return hashlib.new(algorithm, data).hexdigest()


def get_file_extension(filename: str) -> str:
    """Return lowercased extension without leading dot."""
    return Path(filename).suffix.lstrip(".").lower()


def guess_mime_type(filename: str) -> str:
    """Best-effort MIME type from filename."""
    mime, _ = mimetypes.guess_type(filename)
    return mime or "application/octet-stream"


def safe_filename(filename: str) -> str:
    """Sanitise *filename* so it is safe to store on disk."""
    name = Path(filename).name
    # Replace spaces and non-alphanumeric chars (except dot/dash/underscore)
    safe = "".join(c if c.isalnum() or c in "._- " else "_" for c in name)
    return safe.strip()


def build_upload_path(upload_dir: str, user_id: str, filename: str) -> Path:
    """Build a full upload path under *upload_dir/user_id/filename*."""
    return Path(upload_dir) / user_id / safe_filename(filename)


def paginate(items: list, page: int, page_size: int) -> list:
    """Return a slice of *items* for the requested page (1-indexed)."""
    start = (page - 1) * page_size
    return items[start : start + page_size]


def truncate_text(text: str, max_chars: int = 500, suffix: str = "…") -> str:
    """Truncate *text* to *max_chars*, appending *suffix* if cut."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + suffix
