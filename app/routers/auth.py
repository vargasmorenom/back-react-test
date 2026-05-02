from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_db
from app.middleware.auth import get_current_user_id
from app.repositories.user_repository import UserRepository
from app.schemas.response import success, error
from app.schemas.user import (
    RefreshTokenRequest,
    UserLoginRequest,
    UserRegisterRequest,
)
from app.services.auth_service import AuthError, AuthService

router = APIRouter()


def _get_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(db))


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo usuario",
    responses={
        201: {"description": "Usuario registrado exitosamente"},
        409: {"description": "El correo ya está registrado"},
        422: {"description": "Datos de entrada inválidos"},
    },
)
async def register(body: UserRegisterRequest, svc: AuthService = Depends(_get_service)):
    try:
        result = await svc.register(body.name, body.email, body.password)
        return success(result, "Usuario registrado exitosamente")
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=error(e.message))


@router.post(
    "/login",
    summary="Iniciar sesión",
    responses={
        200: {"description": "Login exitoso"},
        401: {"description": "Credenciales inválidas"},
        422: {"description": "Datos de entrada inválidos"},
    },
)
async def login(body: UserLoginRequest, svc: AuthService = Depends(_get_service)):
    try:
        result = await svc.login(body.email, body.password)
        return success(result, "Login exitoso")
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=error(e.message))


@router.post(
    "/refresh-token",
    summary="Renovar access token",
    responses={
        200: {"description": "Token renovado"},
        401: {"description": "Refresh token inválido"},
    },
)
async def refresh_token(body: RefreshTokenRequest, svc: AuthService = Depends(_get_service)):
    try:
        result = await svc.refresh_token(body.refresh_token)
        return success(result, "Token renovado")
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=error(e.message))


@router.get(
    "/me",
    summary="Obtener perfil del usuario autenticado",
    responses={
        200: {"description": "Perfil del usuario"},
        401: {"description": "No autenticado"},
    },
)
async def me(
    user_id: str = Depends(get_current_user_id),
    svc: AuthService = Depends(_get_service),
):
    try:
        result = await svc.get_me(user_id)
        return success(result)
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=error(e.message))


@router.post(
    "/logout",
    summary="Cerrar sesión",
    responses={
        200: {"description": "Sesión cerrada"},
        401: {"description": "No autenticado"},
    },
)
async def logout(
    user_id: str = Depends(get_current_user_id),
    svc: AuthService = Depends(_get_service),
):
    await svc.logout(user_id)
    return success({}, "Sesión cerrada exitosamente")
