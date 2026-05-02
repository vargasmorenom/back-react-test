from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class PostStatus(str, Enum):
    pendiente = "pendiente"
    en_progreso = "en progreso"
    completado = "completado"


class PostDocument(BaseModel):
    """Representa el documento MongoDB de una tarea."""

    id: str = Field(alias="_id")
    title: str
    description: str = ""
    status: PostStatus = PostStatus.pendiente
    user: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"populate_by_name": True}
