# tests/test_lrsc.py
import pytest
from unittest.mock import patch, MagicMock
from backend.lrsc.collector import capture_project, Session
import asyncio


@pytest.mark.asyncio
async def test_capture_project_empty():
    """Should return empty list when no long-running jobs found."""
    with patch("backend.lrsc.collector.get_bq_client_for_project") as mock_client:
        mock_client.return_value.query.return_value.result.return_value = []
        result = await capture_project("test-project")
        assert result == []


@pytest.mark.asyncio
async def test_capture_project_handles_error():
    """Should return empty list on BQ error (not raise)."""
    with patch("backend.lrsc.collector.get_bq_client_for_project") as mock_client:
        mock_client.side_effect = Exception("BQ unavailable")
        result = await capture_project("bad-project")
        assert result == []
