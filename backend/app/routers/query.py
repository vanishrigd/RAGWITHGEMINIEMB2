import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.models.schemas import QueryRequest, QueryResponse, SourceReference
from app.services.rag_pipeline import rag_query, rag_query_stream

logger = logging.getLogger(__name__)
router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest) -> QueryResponse:
    logger.info("Non-streaming query: '%s'", request.question[:80])
    try:
        result = await rag_query(
            question=request.question,
            source_type=request.source_type,
            top_k=request.top_k or 5,
        )
        sources = [SourceReference(**s) for s in result["sources"]]
        return QueryResponse(answer=result["answer"], sources=sources, question=result["question"])
    except Exception as e:
        logger.exception("Query failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query/stream")
async def query_stream(request: QueryRequest) -> StreamingResponse:
    logger.info("Streaming query: '%s'", request.question[:80])
    try:
        return StreamingResponse(
            rag_query_stream(
                question=request.question,
                source_type=request.source_type,
                top_k=request.top_k or 5,
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )
    except Exception as e:
        logger.exception("Streaming query failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
