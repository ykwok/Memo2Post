from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    PROJECT_NAME: str = "Transcript Maximizer API"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/transcript_maximizer"
    VECTOR_DB_URL: str = "postgresql://postgres:postgres@localhost:5432/transcript_maximizer"

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"

    MAX_UPLOAD_SIZE_MB: int = 20
    MAX_TOKEN_LIMIT: int = 8000
    SLIDING_WINDOW_OVERLAP: int = 200

    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
