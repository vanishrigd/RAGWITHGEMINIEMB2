import pytest
from unittest.mock import patch, MagicMock, AsyncMock


@pytest.mark.asyncio
async def test_rag_query_no_context():
    with patch("app.services.rag_pipeline.embed_text", new_callable=AsyncMock) as mock_embed, \
         patch("app.services.rag_pipeline.query_vectors", new_callable=AsyncMock) as mock_query:
        mock_embed.return_value = [0.1] * 768
        mock_query.return_value = []

        from app.services.rag_pipeline import rag_query
        result = await rag_query("What is the meaning of life?")
        assert "could not find" in result["answer"].lower()
        assert result["sources"] == []


@pytest.mark.asyncio
async def test_rag_query_with_context():
    fake_chunks = [
        {"score": 0.9, "metadata": {"source_file": "doc.txt", "source_type": "text", "chunk_index": 0, "content_preview": "42 is the answer", "timestamp": "2026-01-01T00:00:00Z"}}
    ]
    with patch("app.services.rag_pipeline.embed_text", new_callable=AsyncMock) as mock_embed, \
         patch("app.services.rag_pipeline.query_vectors", new_callable=AsyncMock) as mock_query, \
         patch("app.services.rag_pipeline.generate_answer", new_callable=AsyncMock) as mock_gen:
        mock_embed.return_value = [0.1] * 768
        mock_query.return_value = fake_chunks
        mock_gen.return_value = "42 is the answer."

        from app.services.rag_pipeline import rag_query
        result = await rag_query("What is the answer?")
        assert result["answer"] == "42 is the answer."
        assert len(result["sources"]) == 1
