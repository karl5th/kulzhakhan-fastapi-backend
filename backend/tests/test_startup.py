import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from app.main import startup_event
from app.core.config import settings

@pytest.mark.asyncio
async def test_startup_event_creates_admin():
    with patch("app.services.s3_service.s3_service.ensure_bucket_exists", new_callable=AsyncMock) as mock_ensure, \
         patch("app.main.AsyncSessionLocal") as mock_session_factory:
        
        mock_session = AsyncMock()
        mock_session_factory.return_value.__aenter__.return_value = mock_session
        
        # Admin does not exist
        mock_session.execute.return_value.scalar_one_or_none.return_value = None
        
        await startup_event()
        
        mock_ensure.assert_called_once()
        mock_session.add.assert_called_once()
        mock_session.commit.assert_called_once()

@pytest.mark.asyncio
async def test_startup_event_admin_exists():
    with patch("app.services.s3_service.s3_service.ensure_bucket_exists", new_callable=AsyncMock) as mock_ensure, \
         patch("app.main.AsyncSessionLocal") as mock_session_factory:
        
        mock_session = AsyncMock()
        mock_session_factory.return_value.__aenter__.return_value = mock_session
        
        # Admin exists
        mock_session.execute.return_value.scalar_one_or_none.return_value = MagicMock()
        
        await startup_event()
        
        mock_ensure.assert_called_once()
        mock_session.add.assert_not_called()
