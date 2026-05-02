import uuid
from datetime import datetime, timezone
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.utils.security import hash_password


COLLECTION = "users"


def _now() -> datetime:
    return datetime.now(timezone.utc)


class UserRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self._col = db[COLLECTION]

    async def find_by_email(self, email: str) -> Optional[dict]:
        return await self._col.find_one({"email": email.lower()})

    async def find_by_id(self, user_id: str) -> Optional[dict]:
        return await self._col.find_one({"_id": user_id})

    async def create(self, name: str, email: str, password: str) -> dict:
        now = _now()
        doc = {
            "_id": str(uuid.uuid4()),
            "name": name.strip(),
            "email": email.lower().strip(),
            "password": hash_password(password),
            "refresh_token": None,
            "created_at": now,
            "updated_at": now,
        }
        await self._col.insert_one(doc)
        return doc

    async def set_refresh_token(self, user_id: str, token: Optional[str]) -> None:
        await self._col.update_one(
            {"_id": user_id},
            {"$set": {"refresh_token": token, "updated_at": _now()}},
        )

    async def find_by_refresh_token(self, token: str) -> Optional[dict]:
        return await self._col.find_one({"refresh_token": token})
