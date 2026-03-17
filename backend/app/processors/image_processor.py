import logging
from typing import List, Tuple
import io

from PIL import Image

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}
MAX_IMAGES_PER_BATCH = 6
MIME_MAP = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}


def validate_image(filename: str) -> None:
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Image '{filename}' must be PNG or JPEG, got '{ext}'")


def get_mime_type(filename: str) -> str:
    ext = "." + filename.rsplit(".", 1)[-1].lower()
    return MIME_MAP.get(ext, "image/jpeg")


def batch_images(images: List[Tuple[str, bytes]]) -> List[List[Tuple[str, bytes]]]:
    """Split (filename, bytes) list into batches of max 6."""
    batches = []
    for start in range(0, len(images), MAX_IMAGES_PER_BATCH):
        batches.append(images[start : start + MAX_IMAGES_PER_BATCH])
    return batches
