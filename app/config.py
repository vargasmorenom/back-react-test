from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "seek_tasks"

    JWT_SECRET: str = "change-this-secret-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    APP_TITLE: str = "Seek Tasks API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False


settings = Settings()
