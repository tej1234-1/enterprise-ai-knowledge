
from pathlib import Path

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)

from sqlalchemy import URL


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    DB_HOST: str
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 20

    # Local LLM configuration

    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen2.5:3b"
    OLLAMA_TIMEOUT: int = 180
    OLLAMA_TEMPERATURE: float = 0.2
    OLLAMA_MAX_TOKENS: int = 512
    OLLAMA_CONTEXT_SIZE: int = 4096

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
    )

    @property
    def database_url(self) -> URL:

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
        )

    @property
    def upload_path(self) -> Path:

        return BASE_DIR / self.UPLOAD_DIR

    @property
    def max_upload_size(self) -> int:

        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


settings = Settings()
