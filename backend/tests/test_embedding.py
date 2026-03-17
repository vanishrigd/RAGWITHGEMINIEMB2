import pytest
from unittest.mock import MagicMock, patch


@pytest.mark.asyncio
async def test_embed_text_returns_768_floats():
    mock_response = MagicMock()
    mock_response.data = [MagicMock(embedding=[0.1] * 768)]

    with patch("app.services.embedding.euri_client") as mock_client:
        mock_client.embeddings.create.return_value = mock_response
        from app.services.embedding import embed_text
        result = await embed_text("Hello world")
        assert len(result) == 768
        assert all(isinstance(v, float) for v in result)


@pytest.mark.asyncio
async def test_embed_texts_batch():
    mock_response = MagicMock()
    mock_response.data = [MagicMock(embedding=[0.1] * 768) for _ in range(3)]

    with patch("app.services.embedding.euri_client") as mock_client:
        mock_client.embeddings.create.return_value = mock_response
        from app.services.embedding import embed_texts
        result = await embed_texts(["a", "b", "c"])
        assert len(result) == 3
        assert all(len(v) == 768 for v in result)
