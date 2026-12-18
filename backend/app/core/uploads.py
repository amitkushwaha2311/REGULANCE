"""Bounded streaming upload reader and portable filename sanitization."""

from fastapi import UploadFile


class UploadTooLargeError(ValueError):
    """Raised when an upload exceeds max_bytes during bounded chunk reading."""


async def read_upload_bounded(
    upload: UploadFile,
    *,
    max_bytes: int,
    chunk_size: int = 64 * 1024,
) -> bytes:
    """Read an UploadFile in bounded chunks, stopping at max_bytes + 1 bytes.

    Always closes the UploadFile in a finally block to release resources.
    """
    buffer = bytearray()
    try:
        while True:
            remaining_plus_one = (max_bytes + 1) - len(buffer)
            if remaining_plus_one <= 0:
                raise UploadTooLargeError("PAYLOAD_TOO_LARGE")
            to_read = min(chunk_size, remaining_plus_one)
            chunk = await upload.read(to_read)
            if not chunk:
                break
            buffer.extend(chunk)
            if len(buffer) > max_bytes:
                raise UploadTooLargeError("PAYLOAD_TOO_LARGE")
        return bytes(buffer)
    finally:
        await upload.close()


def sanitize_filename(raw_name: str | None) -> str | None:
    """Strip POSIX and Windows path components and reject empty/dot-only names."""
    if not raw_name:
        return None
    normalized = raw_name.replace("\\", "/")
    base = normalized.rsplit("/", 1)[-1].strip()
    if not base or base in {".", ".."}:
        return None
    return base[:255]
