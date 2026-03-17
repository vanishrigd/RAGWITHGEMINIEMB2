import logging
from typing import List, Tuple

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".mp4", ".mov"}
MIME_MAP = {".mp4": "video/mp4", ".mov": "video/quicktime"}
MAX_SEGMENT_BYTES = 50 * 1024 * 1024  # 50 MB per segment as a proxy for ~120s


def validate_video(filename: str) -> None:
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Video '{filename}' must be MP4 or MOV, got '{ext}'")


def get_mime_type(filename: str) -> str:
    ext = "." + filename.rsplit(".", 1)[-1].lower()
    return MIME_MAP.get(ext, "video/mp4")


def segment_video(video_bytes: bytes, filename: str) -> List[Tuple[int, bytes]]:
    """
    Split video bytes into segments.
    Uses byte-size heuristic: each segment ~50MB (proxy for 120s at ~3Mbps).
    Returns list of (segment_index, segment_bytes).
    """
    segments = []
    total = len(video_bytes)
    if total <= MAX_SEGMENT_BYTES:
        return [(0, video_bytes)]
    start = 0
    idx = 0
    while start < total:
        end = min(start + MAX_SEGMENT_BYTES, total)
        segments.append((idx, video_bytes[start:end]))
        start = end
        idx += 1
    logger.info("Video '%s' split into %d segments", filename, len(segments))
    return segments
