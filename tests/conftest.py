import pytest
from unittest.mock import AsyncMock, MagicMock


@pytest.fixture
def mock_user_repo():
    repo = MagicMock()
    repo.find_by_email = AsyncMock(return_value=None)
    repo.find_by_id = AsyncMock(return_value=None)
    repo.create = AsyncMock()
    repo.set_refresh_token = AsyncMock(return_value=None)
    repo.find_by_refresh_token = AsyncMock(return_value=None)
    return repo


@pytest.fixture
def mock_post_repo():
    repo = MagicMock()
    repo.find_all_by_user = AsyncMock(return_value=[])
    repo.find_by_id = AsyncMock(return_value=None)
    repo.find_by_id_and_user = AsyncMock(return_value=None)
    repo.create = AsyncMock()
    repo.update = AsyncMock(return_value=None)
    repo.delete = AsyncMock(return_value=False)
    return repo


@pytest.fixture
def sample_user():
    return {
        "_id": "user-123",
        "name": "Test User",
        "email": "test@example.com",
        "password": "$2b$10$hashedpassword",
        "refresh_token": None,
    }


@pytest.fixture
def sample_post():
    from datetime import datetime, timezone
    return {
        "_id": "post-abc",
        "title": "Mi tarea",
        "description": "Descripción",
        "status": "pendiente",
        "user": "user-123",
        "created_at": datetime(2024, 1, 1, tzinfo=timezone.utc),
        "updated_at": datetime(2024, 1, 1, tzinfo=timezone.utc),
    }
