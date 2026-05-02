from pydantic import BaseModel, Field, field_validator
from typing import Optional
from app.models.post import PostStatus


class PostCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(default="", max_length=2000)
    status: Optional[PostStatus] = PostStatus.pendiente

    @field_validator("title")
    @classmethod
    def title_strip(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("El título no puede estar vacío")
        return stripped


class PostUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[PostStatus] = None

    @field_validator("title")
    @classmethod
    def title_strip(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            stripped = v.strip()
            if not stripped:
                raise ValueError("El título no puede estar vacío")
            return stripped
        return v

    def has_updates(self) -> bool:
        return any(v is not None for v in self.model_dump().values())


class PostPublic(BaseModel):
    id: str = Field(alias="_id")
    title: str
    description: str
    status: PostStatus
    user: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    model_config = {"populate_by_name": True}
