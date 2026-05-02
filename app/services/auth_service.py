from typing import Optional

from app.repositories.user_repository import UserRepository
from app.utils.jwt import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.utils.security import verify_password


class AuthError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class AuthService:
    def __init__(self, repo: UserRepository):
        self._repo = repo

    async def register(self, name: str, email: str, password: str) -> dict:
        if await self._repo.find_by_email(email):
            raise AuthError("El correo ya está registrado", 409)

        user = await self._repo.create(name, email, password)
        access_token = create_access_token(user["_id"])
        refresh_token = create_refresh_token(user["_id"])
        await self._repo.set_refresh_token(user["_id"], refresh_token)

        return {
            "accessToken": access_token,
            "refreshToken": refresh_token,
            "user": {"_id": user["_id"], "name": user["name"], "email": user["email"]},
        }

    async def login(self, email: str, password: str) -> dict:
        user = await self._repo.find_by_email(email)
        if not user or not verify_password(password, user["password"]):
            raise AuthError("Credenciales inválidas", 401)

        access_token = create_access_token(user["_id"])
        refresh_token = create_refresh_token(user["_id"])
        await self._repo.set_refresh_token(user["_id"], refresh_token)

        return {
            "accessToken": access_token,
            "refreshToken": refresh_token,
            "user": {"_id": user["_id"], "name": user["name"], "email": user["email"]},
        }

    async def refresh_token(self, token: str) -> dict:
        user_id = decode_refresh_token(token)
        if not user_id:
            raise AuthError("Refresh token inválido o expirado", 401)

        user = await self._repo.find_by_id(user_id)
        if not user or user.get("refresh_token") != token:
            raise AuthError("Refresh token no reconocido", 401)

        new_access = create_access_token(user_id)
        new_refresh = create_refresh_token(user_id)
        await self._repo.set_refresh_token(user_id, new_refresh)

        return {"accessToken": new_access, "refreshToken": new_refresh}

    async def logout(self, user_id: str) -> None:
        await self._repo.set_refresh_token(user_id, None)

    async def get_me(self, user_id: str) -> dict:
        user = await self._repo.find_by_id(user_id)
        if not user:
            raise AuthError("Usuario no encontrado", 404)
        return {"_id": user["_id"], "name": user["name"], "email": user["email"]}
