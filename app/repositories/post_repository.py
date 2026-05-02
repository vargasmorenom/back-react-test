import uuid
from datetime import datetime, timezone
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase


COLLECTION = "posts"


def _now() -> datetime:
    return datetime.now(timezone.utc)


class PostRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self._col = db[COLLECTION]

    async def find_all_by_user(self, user_id: str) -> list[dict]:
        cursor = self._col.find({"user": user_id}).sort("created_at", -1)
        return await cursor.to_list(length=None)

    async def find_by_id(self, post_id: str) -> Optional[dict]:
        return await self._col.find_one({"_id": post_id})

    async def find_by_id_and_user(self, post_id: str, user_id: str) -> Optional[dict]:
        return await self._col.find_one({"_id": post_id, "user": user_id})

    async def create(self, title: str, description: str, user_id: str, status: str = "pendiente") -> dict:
        now = _now()
        doc = {
            "_id": str(uuid.uuid4()),
            "title": title.strip(),
            "description": description.strip() if description else "",
            "status": status,
            "user": user_id,
            "created_at": now,
            "updated_at": now,
        }
        await self._col.insert_one(doc)
        return doc

    async def update(self, post_id: str, user_id: str, fields: dict) -> Optional[dict]:
        fields["updated_at"] = _now()
        result = await self._col.find_one_and_update(
            {"_id": post_id, "user": user_id},
            {"$set": fields},
            return_document=True,
        )
        return result

    async def delete(self, post_id: str, user_id: str) -> bool:
        result = await self._col.delete_one({"_id": post_id, "user": user_id})
        return result.deleted_count == 1
