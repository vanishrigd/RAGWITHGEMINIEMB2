import logging
import base64
from typing import List
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.services.euri_client import euri_client

logger = logging.getLogger(__name__)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def embed_text(text: str) -> List[float]:
    """Embed a single text string (max 8192 tokens)."""
    logger.info("Embedding text chunk (len=%d)", len(text))
    response = euri_client.embeddings.create(
        model=settings.euri_embedding_model,
        input=text,
        dimensions=settings.embedding_dimensions,
    )
    return response.data[0].embedding


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def embed_texts(texts: List[str]) -> List[List[float]]:
    """Embed multiple text strings in a single batch call."""
    logger.info("Batch embedding %d text chunks", len(texts))
    response = euri_client.embeddings.create(
        model=settings.euri_embedding_model,
        input=texts,
        dimensions=settings.embedding_dimensions,
    )
    return [item.embedding for item in response.data]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def embed_image_bytes(image_bytes: bytes, mime_type: str = "image/jpeg") -> List[float]:
    """Embed a single image by base64-encoding it and passing as input."""
    logger.info("Embedding image (mime=%s, size=%d bytes)", mime_type, len(image_bytes))
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    data_uri = f"data:{mime_type};base64,{b64}"
    response = euri_client.embeddings.create(
        model=settings.euri_embedding_model,
        input=data_uri,
        dimensions=settings.embedding_dimensions,
    )
    return response.data[0].embedding


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def embed_audio_bytes(audio_bytes: bytes, mime_type: str = "audio/mpeg") -> List[float]:
    """Embed audio natively — no transcription needed."""
    logger.info("Embedding audio (mime=%s, size=%d bytes)", mime_type, len(audio_bytes))
    b64 = base64.b64encode(audio_bytes).decode("utf-8")
    data_uri = f"data:{mime_type};base64,{b64}"
    response = euri_client.embeddings.create(
        model=settings.euri_embedding_model,
        input=data_uri,
        dimensions=settings.embedding_dimensions,
    )
    return response.data[0].embedding


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def embed_video_bytes(video_bytes: bytes, mime_type: str = "video/mp4") -> List[float]:
    """Embed a video clip (max 120 seconds)."""
    logger.info("Embedding video (mime=%s, size=%d bytes)", mime_type, len(video_bytes))
    b64 = base64.b64encode(video_bytes).decode("utf-8")
    data_uri = f"data:{mime_type};base64,{b64}"
    response = euri_client.embeddings.create(
        model=settings.euri_embedding_model,
        input=data_uri,
        dimensions=settings.embedding_dimensions,
    )
    return response.data[0].embedding
