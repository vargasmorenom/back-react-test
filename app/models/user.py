from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserDocument(BaseModel):
    """Representa el documento MongoDB del usuario."""

    id: str = Field(alias="_id")
    name: str
    email: EmailStr
    password: str
    refresh_token: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"populate_by_name": True}
