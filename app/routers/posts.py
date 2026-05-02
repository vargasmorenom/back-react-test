from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database import get_db
from app.middleware.auth import get_current_user_id
from app.repositories.post_repository import PostRepository
from app.schemas.post import PostCreateRequest, PostUpdateRequest
from app.schemas.response import success, error
from app.services.post_service import PostError, PostService

router = APIRouter()


def _get_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> PostService:
    return PostService(PostRepository(db))


@router.get(
    "",
    summary="Obtener todas las tareas del usuario",
    responses={
        200: {"description": "Lista de tareas"},
        401: {"description": "No autenticado"},
    },
)
async def get_posts(
    user_id: str = Depends(get_current_user_id),
    svc: PostService = Depends(_get_service),
):
    posts = await svc.get_posts(user_id)
    return success(posts)


@router.get(
    "/{post_id}",
    summary="Obtener una tarea por ID",
    responses={
        200: {"description": "Tarea encontrada"},
        401: {"description": "No autenticado"},
        404: {"description": "Tarea no encontrada"},
    },
)
async def get_post(
    post_id: str,
    user_id: str = Depends(get_current_user_id),
    svc: PostService = Depends(_get_service),
):
    try:
        post = await svc.get_post(post_id, user_id)
        return success(post)
    except PostError as e:
        raise HTTPException(status_code=e.status_code, detail=error(e.message))


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Crear nueva tarea",
    responses={
        201: {"description": "Tarea creada"},
        401: {"description": "No autenticado"},
        422: {"description": "Datos inválidos"},
    },
)
async def create_post(
    body: PostCreateRequest,
    user_id: str = Depends(get_current_user_id),
    svc: PostService = Depends(_get_service),
):
    post = await svc.create_post(body.title, body.description or "", user_id, (body.status or "pendiente").value)
    return success(post, "Tarea creada exitosamente")


@router.put(
    "/{post_id}",
    summary="Actualizar una tarea",
    responses={
        200: {"description": "Tarea actualizada"},
        401: {"description": "No autenticado"},
        404: {"description": "Tarea no encontrada"},
        422: {"description": "Datos inválidos"},
    },
)
async def update_post(
    post_id: str,
    body: PostUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    svc: PostService = Depends(_get_service),
):
    fields = {k: v for k, v in body.model_dump().items() if v is not None}
    try:
        post = await svc.update_post(post_id, user_id, fields)
        return success(post, "Tarea actualizada exitosamente")
    except PostError as e:
        raise HTTPException(status_code=e.status_code, detail=error(e.message))


@router.delete(
    "/{post_id}",
    summary="Eliminar una tarea",
    responses={
        200: {"description": "Tarea eliminada"},
        401: {"description": "No autenticado"},
        404: {"description": "Tarea no encontrada"},
    },
)
async def delete_post(
    post_id: str,
    user_id: str = Depends(get_current_user_id),
    svc: PostService = Depends(_get_service),
):
    try:
        await svc.delete_post(post_id, user_id)
        return success({}, "Tarea eliminada exitosamente")
    except PostError as e:
        raise HTTPException(status_code=e.status_code, detail=error(e.message))
