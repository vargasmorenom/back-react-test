from typing import Any, Optional
from pydantic import BaseModel


class ApiResponse(BaseModel):
    data: Any = None
    message: str = "Operación exitosa"


class ApiError(BaseModel):
    message: str


def success(data: Any = None, message: str = "Operación exitosa") -> dict:
    return {"data": data, "message": message}


def error(message: str) -> dict:
    return {"message": message}
