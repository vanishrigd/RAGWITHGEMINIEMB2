import logging
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models.schemas import HealthResponse, IngestedFilesResponse, IngestedFile
from app.routers import ingest, query
from app.services.vectorstore import list_ingested_files

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="Multimodal RAG API",
    description="RAG system with Gemini Embedding 2 Preview via Euri API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest.router)
app.include_router(query.router)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.get("/ingested", response_model=IngestedFilesResponse)
async def list_ingested() -> IngestedFilesResponse:
    files_data = await list_ingested_files()
    files = [IngestedFile(**f) for f in files_data]
    return IngestedFilesResponse(files=files, total=len(files))
