"""Local disk storage backend."""

import os
import shutil
from pathlib import Path

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def ensure_upload_dir(user_id: str) -> Path:
    """Create and return the upload directory for a user."""
    path = Path(settings.upload_dir) / user_id
    path.mkdir(parents=True, exist_ok=True)
    return path


async def save_file(
    data: bytes,
    filename: str,
    user_id: str,
) -> Path:
    """Write *data* to disk under the user's upload directory.

    Returns:
        Absolute Path where the file was saved.
    """
    upload_dir = ensure_upload_dir(user_id)
    dest = upload_dir / filename
    dest.write_bytes(data)
    logger.debug("File saved", path=str(dest), size=len(data))
    return dest


async def delete_file(file_path: str | Path) -> bool:
    """Delete a file from disk. Returns True if deleted, False if not found."""
    path = Path(file_path)
    if path.exists():
        path.unlink()
        logger.debug("File deleted", path=str(path))
        return True
    logger.warning("File not found for deletion", path=str(path))
    return False


async def get_file_bytes(file_path: str | Path) -> bytes:
    """Read and return file bytes."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_bytes()


def file_exists(file_path: str | Path) -> bool:
    return Path(file_path).exists()
