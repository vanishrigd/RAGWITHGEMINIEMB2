import logging
from typing import List, Tuple
import io

import PyPDF2

logger = logging.getLogger(__name__)

MAX_PAGES_PER_BATCH = 6


def extract_pdf_pages(pdf_bytes: bytes) -> List[Tuple[int, str]]:
    """Extract text from each page of a PDF. Returns list of (page_num, text)."""
    reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        pages.append((i, text.strip()))
    logger.info("PDF has %d pages", len(pages))
    return pages


def batch_pdf_pages(pages: List[Tuple[int, str]]) -> List[List[Tuple[int, str]]]:
    """Split pages into batches of max 6 pages for embedding."""
    batches = []
    for start in range(0, len(pages), MAX_PAGES_PER_BATCH):
        batches.append(pages[start : start + MAX_PAGES_PER_BATCH])
    return batches


def validate_pdf(filename: str) -> None:
    if not filename.lower().endswith(".pdf"):
        raise ValueError(f"File '{filename}' is not a PDF")
