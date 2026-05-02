import pytest
from datetime import datetime, timezone

from app.services.post_service import PostError, PostService


USER_ID = "user-123"


@pytest.mark.asyncio
async def test_get_posts_returns_list(mock_post_repo, sample_post):
    mock_post_repo.find_all_by_user.return_value = [sample_post]

    svc = PostService(mock_post_repo)
    result = await svc.get_posts(USER_ID)

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["_id"] == "post-abc"
    mock_post_repo.find_all_by_user.assert_awaited_once_with(USER_ID)


@pytest.mark.asyncio
async def test_get_posts_empty(mock_post_repo):
    mock_post_repo.find_all_by_user.return_value = []

    svc = PostService(mock_post_repo)
    result = await svc.get_posts(USER_ID)

    assert result == []


@pytest.mark.asyncio
async def test_get_post_found(mock_post_repo, sample_post):
    mock_post_repo.find_by_id_and_user.return_value = sample_post

    svc = PostService(mock_post_repo)
    result = await svc.get_post("post-abc", USER_ID)

    assert result["_id"] == "post-abc"
    assert result["title"] == "Mi tarea"


@pytest.mark.asyncio
async def test_get_post_not_found(mock_post_repo):
    mock_post_repo.find_by_id_and_user.return_value = None

    svc = PostService(mock_post_repo)
    with pytest.raises(PostError) as exc:
        await svc.get_post("nonexistent", USER_ID)

    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_create_post_default_status(mock_post_repo, sample_post):
    mock_post_repo.create.return_value = sample_post

    svc = PostService(mock_post_repo)
    result = await svc.create_post("Mi tarea", "Descripción", USER_ID)

    assert result["status"] == "pendiente"
    mock_post_repo.create.assert_awaited_once_with("Mi tarea", "Descripción", USER_ID, "pendiente")


@pytest.mark.asyncio
async def test_create_post_custom_status(mock_post_repo, sample_post):
    in_progress = {**sample_post, "status": "en progreso"}
    mock_post_repo.create.return_value = in_progress

    svc = PostService(mock_post_repo)
    result = await svc.create_post("Mi tarea", "", USER_ID, "en progreso")

    assert result["status"] == "en progreso"
    mock_post_repo.create.assert_awaited_once_with("Mi tarea", "", USER_ID, "en progreso")


@pytest.mark.asyncio
async def test_create_post_serializes_dates(mock_post_repo, sample_post):
    mock_post_repo.create.return_value = sample_post

    svc = PostService(mock_post_repo)
    result = await svc.create_post("Mi tarea", "", USER_ID)

    assert isinstance(result["created_at"], str)
    assert isinstance(result["updated_at"], str)


@pytest.mark.asyncio
async def test_update_post_success(mock_post_repo, sample_post):
    updated = {**sample_post, "status": "completado"}
    mock_post_repo.update.return_value = updated

    svc = PostService(mock_post_repo)
    result = await svc.update_post("post-abc", USER_ID, {"status": "completado"})

    assert result["status"] == "completado"
    mock_post_repo.update.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_post_empty_fields(mock_post_repo):
    svc = PostService(mock_post_repo)
    with pytest.raises(PostError) as exc:
        await svc.update_post("post-abc", USER_ID, {})

    assert exc.value.status_code == 422
    mock_post_repo.update.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_post_not_found(mock_post_repo):
    mock_post_repo.update.return_value = None

    svc = PostService(mock_post_repo)
    with pytest.raises(PostError) as exc:
        await svc.update_post("post-abc", USER_ID, {"title": "Nuevo"})

    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_delete_post_success(mock_post_repo):
    mock_post_repo.delete.return_value = True

    svc = PostService(mock_post_repo)
    await svc.delete_post("post-abc", USER_ID)

    mock_post_repo.delete.assert_awaited_once_with("post-abc", USER_ID)


@pytest.mark.asyncio
async def test_delete_post_not_found(mock_post_repo):
    mock_post_repo.delete.return_value = False

    svc = PostService(mock_post_repo)
    with pytest.raises(PostError) as exc:
        await svc.delete_post("nonexistent", USER_ID)

    assert exc.value.status_code == 404
