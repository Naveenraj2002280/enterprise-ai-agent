"""High-level file management: combines storage + validation."""

from pathlib import Path

from app.core.logging import get_logger
from app.storage.local_storage import save_file, delete_file, file_exists
from app.utils.helpers import hash_bytes, safe_filename
from app.utils.validators import validate_upload

logger = get_logger(__name__)


async def handle_upload(
    file_data: bytes,
    original_filename: str,
    user_id: str,
) -> dict:
    """Validate and persist an uploaded file.

    Args:
        file_data: Raw bytes of the uploaded file.
        original_filename: The name provided by the client.
        user_id: The uploading user's UUID string.

    Returns:
        Dict with keys: saved_path, safe_name, file_hash, file_size.

    Raises:
        ValueError: If validation fails.
    """
    ok, error = validate_upload(original_filename, len(file_data))
    if not ok:
        raise ValueError(error)

    safe_name = safe_filename(original_filename)
    file_hash = hash_bytes(file_data)
    saved_path = await save_file(file_data, safe_name, user_id)

    logger.info(
        "Upload handled",
        user_id=user_id,
        filename=safe_name,
        size=len(file_data),
    )

    return {
        "saved_path": str(saved_path),
        "safe_name": safe_name,
        "file_hash": file_hash,
        "file_size": len(file_data),
    }


async def remove_upload(file_path: str | Path) -> bool:
    """Remove an uploaded file from storage."""
    return await delete_file(file_path)
