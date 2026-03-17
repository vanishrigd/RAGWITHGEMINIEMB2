import json
import logging
from typing import List, Dict, Any, AsyncGenerator

from app.config import settings
from app.services.euri_client import euri_client

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a helpful assistant that answers questions strictly based on the provided context.
If the context does not contain enough information to answer the question, say:
"I don't have enough information in the provided context to answer that question."
Do not hallucinate or make up information. Be concise and accurate."""


def _build_messages(question: str, context_chunks: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    context_text = "\n\n".join(
        f"[Source {i+1} | {c['metadata'].get('source_type','?')} | {c['metadata'].get('source_file','?')}]\n"
        f"{c['metadata'].get('content_preview', '(non-text content)')}"
        for i, c in enumerate(context_chunks)
    )
    user_message = f"Context:\n{context_text}\n\nQuestion: {question}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]


async def generate_answer(question: str, context_chunks: List[Dict[str, Any]]) -> str:
    """Generate a non-streaming answer."""
    messages = _build_messages(question, context_chunks)
    logger.info("Generating answer for question: '%s'", question[:80])
    response = euri_client.chat.completions.create(
        model=settings.euri_llm_model,
        messages=messages,
        max_tokens=settings.llm_max_tokens,
        temperature=settings.llm_temperature,
    )
    return response.choices[0].message.content


async def stream_answer(
    question: str, context_chunks: List[Dict[str, Any]]
) -> AsyncGenerator[str, None]:
    """Stream answer tokens as SSE events, then send sources, then [DONE]."""
    messages = _build_messages(question, context_chunks)
    logger.info("Streaming answer for question: '%s'", question[:80])

    stream = euri_client.chat.completions.create(
        model=settings.euri_llm_model,
        messages=messages,
        max_tokens=settings.llm_max_tokens,
        temperature=settings.llm_temperature,
        stream=True,
    )

    for chunk in stream:
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        if delta and delta.content:
            yield f"data: {json.dumps({'content': delta.content})}\n\n"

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
    yield f"data: {json.dumps({'sources': sources})}\n\n"
    yield "data: [DONE]\n\n"
