import pytest
import json
from unittest.mock import patch, AsyncMock, MagicMock
from app.services.s3_service import s3_service

@pytest.mark.asyncio
async def test_ensure_bucket_exists_not_found():
    with patch("app.services.s3_service.get_s3_client") as mock_get_client:
        mock_s3 = AsyncMock()
        mock_s3.head_bucket.side_effect = Exception("Not Found")
        mock_get_client.return_value.__aenter__.return_value = mock_s3
        
        await s3_service.ensure_bucket_exists()
        
        mock_s3.create_bucket.assert_called_once_with(Bucket=s3_service.bucket_name)
        mock_s3.put_bucket_policy.assert_called_once()

@pytest.mark.asyncio
async def test_ensure_bucket_exists_already_exists():
    with patch("app.services.s3_service.get_s3_client") as mock_get_client:
        mock_s3 = AsyncMock()
        mock_s3.head_bucket.return_value = {}
        mock_get_client.return_value.__aenter__.return_value = mock_s3
        
        await s3_service.ensure_bucket_exists()
        
        mock_s3.create_bucket.assert_not_called()

@pytest.mark.asyncio
async def test_delete_file_failure():
    with patch("app.services.s3_service.get_s3_client") as mock_get_client:
        mock_s3 = AsyncMock()
        mock_s3.delete_object.side_effect = Exception("Delete error")
        mock_get_client.return_value.__aenter__.return_value = mock_s3
        
        # Should not raise exception
        await s3_service.delete_file("test-key")
        mock_s3.delete_object.assert_called_once()

@pytest.mark.asyncio
async def test_upload_file():
    mock_file = MagicMock()
    mock_file.filename = "test.png"
    mock_file.content_type = "image/png"
    mock_file.read = AsyncMock(return_value=b"content")
    
    with patch("app.services.s3_service.get_s3_client") as mock_get_client:
        mock_s3 = AsyncMock()
        mock_get_client.return_value.__aenter__.return_value = mock_s3
        
        key = await s3_service.upload_file(mock_file)
        
        assert key.endswith(".png")
        mock_s3.put_object.assert_called_once()

@pytest.mark.asyncio
async def test_get_s3_client():
    from app.core.s3 import get_s3_client
    client = get_s3_client()
    assert client is not None
