from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import settings


class Database:
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None


db_state = Database()


async def connect_db() -> None:
    db_state.client = AsyncIOMotorClient(settings.MONGO_URI)
    db_state.db = db_state.client[settings.MONGO_DB_NAME]


async def close_db() -> None:
    if db_state.client:
        db_state.client.close()


def get_db() -> AsyncIOMotorDatabase:
    if db_state.db is None:
        raise RuntimeError("Database not initialized")
    return db_state.db
