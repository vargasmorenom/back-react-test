from typing import Optional

from app.repositories.post_repository import PostRepository


class PostError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def _serialize(doc: dict) -> dict:
    """Convierte fechas a ISO string para serialización."""
    result = dict(doc)
    for key in ("created_at", "updated_at"):
        if result.get(key) is not None:
            result[key] = result[key].isoformat()
    return result


class PostService:
    def __init__(self, repo: PostRepository):
        self._repo = repo

    async def get_posts(self, user_id: str) -> list[dict]:
        docs = await self._repo.find_all_by_user(user_id)
        return [_serialize(d) for d in docs]

    async def get_post(self, post_id: str, user_id: str) -> dict:
        doc = await self._repo.find_by_id_and_user(post_id, user_id)
        if not doc:
            raise PostError("Tarea no encontrada", 404)
        return _serialize(doc)

    async def create_post(self, title: str, description: str, user_id: str, status: str = "pendiente") -> dict:
        doc = await self._repo.create(title, description, user_id, status)
        return _serialize(doc)

    async def update_post(self, post_id: str, user_id: str, fields: dict) -> dict:
        if not fields:
            raise PostError("No se proporcionaron campos para actualizar", 422)

        doc = await self._repo.update(post_id, user_id, fields)
        if not doc:
            raise PostError("Tarea no encontrada", 404)
        return _serialize(doc)

    async def delete_post(self, post_id: str, user_id: str) -> None:
        deleted = await self._repo.delete(post_id, user_id)
        if not deleted:
            raise PostError("Tarea no encontrada", 404)
