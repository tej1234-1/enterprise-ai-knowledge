
import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


BASE_DIR = Path(__file__).resolve().parents[3]

APP_ENV = os.getenv("APP_ENV", "local").lower()

if APP_ENV not in {"local", "cloud"}:
    raise ValueError("APP_ENV must be local or cloud")

ENV_FILE = BASE_DIR / (
    ".env.cloud" if APP_ENV == "cloud" else ".env"
)


class Settings(BaseSettings):

    # Application configuration
    CORS_ALLOWED_ORIGINS: str = (
        "http://localhost:3000,http://127.0.0.1:3000"
    )
    ENABLE_API_DOCS: bool = False

    # Database configuration
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str
    DB_SSLMODE: str = "prefer"

    # Authentication configuration
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Document storage
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 20

    # Supabase cloud storage
    SUPABASE_URL: str = ""
    SUPABASE_SECRET_KEY: str = ""
    SUPABASE_STORAGE_BUCKET: str = "knowledge-documents"

    # Local AI configuration
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen2.5:3b"
    OLLAMA_TIMEOUT: int = 180
    OLLAMA_TEMPERATURE: float = 0.2
    OLLAMA_MAX_TOKENS: int = 512
    OLLAMA_CONTEXT_SIZE: int = 4096

    # Gemini cloud embeddings
    GEMINI_API_KEY: str = ""
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    GEMINI_EMBEDDING_DIMENSIONS: int = 384
    GEMINI_TIMEOUT: int = 60

    # Groq cloud language model
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = ""
    GROQ_TIMEOUT: int = 60
    GROQ_TEMPERATURE: float = 0.2
    GROQ_MAX_TOKENS: int = 1024

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        hide_input_in_errors=True,
    )

    @property
    def cors_origins(self) -> list[str]:

        origins = [
            origin.strip().rstrip("/")
            for origin in self.CORS_ALLOWED_ORIGINS.split(",")
            if origin.strip()
        ]

        if "*" in origins:
            raise ValueError(
                "Wildcard CORS origins are not allowed"
            )

        return origins

    @property
    def api_docs_enabled(self) -> bool:
        return APP_ENV == "local" or self.ENABLE_API_DOCS

    @property
    def database_url(self) -> URL:

        query = {
            "sslmode": self.DB_SSLMODE,
        }

        if APP_ENV == "cloud":
            query["options"] = (
                "-c search_path=public,extensions"
            )

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME,
            query=query,
        )

    @property
    def upload_path(self) -> Path:
        return BASE_DIR / self.UPLOAD_DIR

    @property
    def max_upload_size(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


settings = Settings()
