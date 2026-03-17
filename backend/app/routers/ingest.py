import logging
from typing import List

from fastapi import APIRouter, HTTPException, UploadFile, File

from app.models.schemas import IngestResponse, TextIngestRequest
from app.processors.text_processor import chunk_text
from app.processors.pdf_processor import extract_pdf_pages, batch_pdf_pages, validate_pdf
from app.processors.image_processor import validate_image, get_mime_type as img_mime, batch_images
from app.processors.audio_processor import validate_audio, get_mime_type as audio_mime
from app.processors.video_processor import validate_video, get_mime_type as video_mime, segment_video
from app.services.embedding import embed_texts, embed_image_bytes, embed_audio_bytes, embed_video_bytes
from app.services.vectorstore import upsert_vectors

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/text", response_model=IngestResponse)
async def ingest_text(request: TextIngestRequest) -> IngestResponse:
    source_name = request.source_name or "text_input"
    logger.info("Ingesting text (source=%s)", source_name)
    try:
        chunks = chunk_text(request.text)
        embeddings = await embed_texts(chunks)
        previews = [c[:200] for c in chunks]
        total = await upsert_vectors(embeddings, "text", source_name, previews)
        return IngestResponse(
            success=True,
            message=f"Text ingested successfully as {total} chunks.",
            chunks_ingested=total,
            source_file=source_name,
            source_type="text",
        )
    except Exception as e:
        logger.exception("Text ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pdf", response_model=IngestResponse)
async def ingest_pdf(file: UploadFile = File(...)) -> IngestResponse:
    logger.info("Ingesting PDF: %s", file.filename)
    try:
        validate_pdf(file.filename)
        pdf_bytes = await file.read()
        pages = extract_pdf_pages(pdf_bytes)
        batches = batch_pdf_pages(pages)
        total = 0
        for batch in batches:
            texts = [text for _, text in batch if text]
            if not texts:
                continue
            embeddings = await embed_texts(texts)
            previews = [t[:200] for t in texts]
            chunk_start = batch[0][0]
            upserted = await upsert_vectors(embeddings, "pdf", file.filename, previews, chunk_start)
            total += upserted
        return IngestResponse(
            success=True,
            message=f"PDF ingested successfully as {total} chunks.",
            chunks_ingested=total,
            source_file=file.filename,
            source_type="pdf",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("PDF ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/image", response_model=IngestResponse)
async def ingest_image(files: List[UploadFile] = File(...)) -> IngestResponse:
    logger.info("Ingesting %d image(s)", len(files))
    try:
        images = []
        for f in files:
            validate_image(f.filename)
            data = await f.read()
            images.append((f.filename, data))

        batches = batch_images(images)
        total = 0
        chunk_idx = 0
        for batch in batches:
            for filename, img_bytes in batch:
                mime = img_mime(filename)
                vec = await embed_image_bytes(img_bytes, mime)
                await upsert_vectors([vec], "image", filename, [""], chunk_idx)
                total += 1
                chunk_idx += 1

        source_name = files[0].filename if len(files) == 1 else f"{len(files)}_images"
        return IngestResponse(
            success=True,
            message=f"Ingested {total} image(s).",
            chunks_ingested=total,
            source_file=source_name,
            source_type="image",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Image ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/audio", response_model=IngestResponse)
async def ingest_audio(file: UploadFile = File(...)) -> IngestResponse:
    logger.info("Ingesting audio: %s", file.filename)
    try:
        validate_audio(file.filename)
        audio_bytes = await file.read()
        mime = audio_mime(file.filename)
        vec = await embed_audio_bytes(audio_bytes, mime)
        total = await upsert_vectors([vec], "audio", file.filename, [""])
        return IngestResponse(
            success=True,
            message="Audio ingested successfully.",
            chunks_ingested=total,
            source_file=file.filename,
            source_type="audio",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Audio ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/video", response_model=IngestResponse)
async def ingest_video(file: UploadFile = File(...)) -> IngestResponse:
    logger.info("Ingesting video: %s", file.filename)
    try:
        validate_video(file.filename)
        video_bytes = await file.read()
        mime = video_mime(file.filename)
        segments = segment_video(video_bytes, file.filename)
        total = 0
        for seg_idx, seg_bytes in segments:
            vec = await embed_video_bytes(seg_bytes, mime)
            await upsert_vectors([vec], "video", file.filename, [""], seg_idx)
            total += 1
        return IngestResponse(
            success=True,
            message=f"Video ingested as {total} segment(s).",
            chunks_ingested=total,
            source_file=file.filename,
            source_type="video",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Video ingestion failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
