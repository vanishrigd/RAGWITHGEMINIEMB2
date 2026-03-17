import logging

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".mp3", ".wav"}
MIME_MAP = {".mp3": "audio/mpeg", ".wav": "audio/wav"}


def validate_audio(filename: str) -> None:
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Audio '{filename}' must be MP3 or WAV, got '{ext}'")


def get_mime_type(filename: str) -> str:
    ext = "." + filename.rsplit(".", 1)[-1].lower()
    return MIME_MAP.get(ext, "audio/mpeg")
