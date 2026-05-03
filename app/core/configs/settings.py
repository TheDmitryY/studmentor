import logging
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    app_name: str = "StudMentor"
    admin_email: str = "test@example.com"
    # log_level: str = "INFO"
    
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/db"

    CHROMA_HOST: str = ""
    CHROMA_PORT: int = 8003
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    S3_ENDPOINT_URL: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "admin"
    S3_SECRET_KEY: str = "password123"
    S3_BUCKET_NAME: str = "student-materials"

    RABBITMQ_URL: str = "amqp://admin:admin@localhost:5673/"
    JWT_SECRET_KEY: str = "very-secret-key"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()