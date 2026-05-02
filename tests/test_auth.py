import pytest
from unittest.mock import AsyncMock, patch

from app.services.auth_service import AuthError, AuthService


@pytest.mark.asyncio
async def test_register_success(mock_user_repo):
    mock_user_repo.find_by_email.return_value = None
    mock_user_repo.create.return_value = {
        "_id": "new-user-id",
        "name": "John",
        "email": "john@example.com",
        "password": "hashed-value",
    }

    svc = AuthService(mock_user_repo)
    result = await svc.register("John", "john@example.com", "secret123")

    assert "accessToken" in result
    assert "refreshToken" in result
    assert result["user"]["email"] == "john@example.com"
    mock_user_repo.create.assert_awaited_once()
    mock_user_repo.set_refresh_token.assert_awaited_once()


@pytest.mark.asyncio
async def test_register_duplicate_email(mock_user_repo, sample_user):
    mock_user_repo.find_by_email.return_value = sample_user

    svc = AuthService(mock_user_repo)
    with pytest.raises(AuthError) as exc:
        await svc.register("Test", "test@example.com", "password123")

    assert exc.value.status_code == 409
    mock_user_repo.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_login_success(mock_user_repo, sample_user):
    mock_user_repo.find_by_email.return_value = sample_user

    svc = AuthService(mock_user_repo)
    with patch("app.services.auth_service.verify_password", return_value=True):
        result = await svc.login("test@example.com", "correctpass")

    assert "accessToken" in result
    assert "refreshToken" in result
    assert result["user"]["_id"] == "user-123"


@pytest.mark.asyncio
async def test_login_wrong_password(mock_user_repo, sample_user):
    mock_user_repo.find_by_email.return_value = sample_user

    svc = AuthService(mock_user_repo)
    with patch("app.services.auth_service.verify_password", return_value=False):
        with pytest.raises(AuthError) as exc:
            await svc.login("test@example.com", "wrongpass")

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_login_user_not_found(mock_user_repo):
    mock_user_repo.find_by_email.return_value = None

    svc = AuthService(mock_user_repo)
    with pytest.raises(AuthError) as exc:
        await svc.login("nobody@example.com", "pass")

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token_success(mock_user_repo, sample_user):
    from app.utils.jwt import create_refresh_token

    token = create_refresh_token("user-123")
    sample_user["refresh_token"] = token
    mock_user_repo.find_by_id.return_value = sample_user

    svc = AuthService(mock_user_repo)
    result = await svc.refresh_token(token)

    assert "accessToken" in result
    assert "refreshToken" in result


@pytest.mark.asyncio
async def test_refresh_token_invalid(mock_user_repo):
    svc = AuthService(mock_user_repo)
    with pytest.raises(AuthError) as exc:
        await svc.refresh_token("invalid.token.here")

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token_mismatch(mock_user_repo, sample_user):
    from app.utils.jwt import create_refresh_token

    real_token = create_refresh_token("user-123")
    sample_user["refresh_token"] = "different-stored-token"
    mock_user_repo.find_by_id.return_value = sample_user

    svc = AuthService(mock_user_repo)
    with pytest.raises(AuthError) as exc:
        await svc.refresh_token(real_token)

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_logout(mock_user_repo):
    svc = AuthService(mock_user_repo)
    await svc.logout("user-123")
    mock_user_repo.set_refresh_token.assert_awaited_once_with("user-123", None)


@pytest.mark.asyncio
async def test_get_me_success(mock_user_repo, sample_user):
    mock_user_repo.find_by_id.return_value = sample_user

    svc = AuthService(mock_user_repo)
    result = await svc.get_me("user-123")

    assert result["_id"] == "user-123"
    assert result["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_get_me_not_found(mock_user_repo):
    mock_user_repo.find_by_id.return_value = None

    svc = AuthService(mock_user_repo)
    with pytest.raises(AuthError) as exc:
        await svc.get_me("nonexistent")

    assert exc.value.status_code == 404
