import pytest
from unittest.mock import MagicMock, patch, AsyncMock


@pytest.mark.asyncio
async def test_upsert_vectors():
    with patch("app.services.vectorstore.index") as mock_index_fn:
        mock_idx = MagicMock()
        mock_index_fn.return_value = mock_idx

        from app.services.vectorstore import upsert_vectors
        vecs = [[0.1] * 768, [0.2] * 768]
        previews = ["chunk 1", "chunk 2"]
        total = await upsert_vectors(vecs, "text", "test.txt", previews)
        assert total == 2
        mock_idx.upsert.assert_called_once()


@pytest.mark.asyncio
async def test_query_vectors():
    match1 = MagicMock(id="doc1__chunk_0", score=0.9, metadata={"source_file": "doc1", "source_type": "text", "chunk_index": 0, "content_preview": "hello", "timestamp": "2026-01-01T00:00:00Z"})
    mock_resp = MagicMock(matches=[match1])

    with patch("app.services.vectorstore.index") as mock_index_fn:
        mock_idx = MagicMock()
        mock_idx.query.return_value = mock_resp
        mock_index_fn.return_value = mock_idx

        from app.services.vectorstore import query_vectors
        results = await query_vectors([0.1] * 768, top_k=5, source_type="text")
        assert len(results) == 1
        assert results[0]["score"] == 0.9
