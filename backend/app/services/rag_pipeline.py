import logging
from typing import List, Dict, Any, Optional, AsyncGenerator

from app.config import settings
from app.services.embedding import embed_text
from app.services.vectorstore import query_vectors
from app.services.llm import generate_answer, stream_answer

logger = logging.getLogger(__name__)


async def rag_query(
    question: str,
    source_type: Optional[str] = None,
    top_k: int = 5,
) -> Dict[str, Any]:
    """Full RAG pipeline: embed query → search Pinecone → generate answer."""
    logger.info("RAG query: '%s' (filter=%s, top_k=%d)", question[:80], source_type, top_k)

    query_vector = await embed_text(question)
    context_chunks = await query_vectors(query_vector, top_k=top_k, source_type=source_type)

    if not context_chunks:
        return {
            "answer": "I could not find any relevant information in the knowledge base.",
            "sources": [],
            "question": question,
        }

    answer = await generate_answer(question, context_chunks)
    sources = [
        {
            "source_file": c["metadata"].get("source_file", ""),
            "source_type": c["metadata"].get("source_type", ""),
            "chunk_index": c["metadata"].get("chunk_index", 0),
            "content_preview": c["metadata"].get("content_preview", ""),
            "score": round(c["score"], 4),
            "timestamp": c["metadata"].get("timestamp", ""),
        }
        for c in context_chunks
    ]
    return {"answer": answer, "sources": sources, "question": question}


async def rag_query_stream(
    question: str,
    source_type: Optional[str] = None,
    top_k: int = 5,
) -> AsyncGenerator[str, None]:
    """Streaming RAG pipeline via SSE."""
    logger.info("Streaming RAG query: '%s' (filter=%s, top_k=%d)", question[:80], source_type, top_k)

    query_vector = await embed_text(question)
    context_chunks = await query_vectors(query_vector, top_k=top_k, source_type=source_type)

    async for event in stream_answer(question, context_chunks):
        yield event
