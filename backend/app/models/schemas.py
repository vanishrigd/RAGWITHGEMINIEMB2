from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TextIngestRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Raw text to ingest")
    source_name: Optional[str] = Field(None, description="Optional name/identifier for the source")


class IngestResponse(BaseModel):
    success: bool
    message: str
    chunks_ingested: int
    source_file: str
    source_type: str


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Question to ask")
    source_type: Optional[str] = Field(None, description="Filter by source type: text, pdf, image, audio, video")
    top_k: Optional[int] = Field(5, ge=1, le=20, description="Number of results to retrieve")


class SourceReference(BaseModel):
    source_file: str
    source_type: str
    chunk_index: int
    content_preview: str
    score: float
    timestamp: str


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceReference]
    question: str


class IngestedFile(BaseModel):
    source_file: str
    source_type: str
    chunks: int
    timestamp: str


class IngestedFilesResponse(BaseModel):
    files: List[IngestedFile]
    total: int


class HealthResponse(BaseModel):
    status: str
    timestamp: str
