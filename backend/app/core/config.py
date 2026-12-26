from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import model_validator
import os
import tempfile

class Settings(BaseSettings):
    PROJECT_NAME: str = "JATAYU"
    TAGLINE: str = "Discover. Analyze. Innovate."
    API_V1_STR: str = "/api"
    SECRET_KEY: str = "jatayu-super-secret-scientific-intelligence-key-2025"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Database
    DATABASE_URL: str = f"sqlite+aiosqlite:///{os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'jatayu.db').replace(os.sep, '/')}"
    POSTGRES_URL: Optional[str] = None

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    # Academic API integrations
    OPENALEX_EMAIL: str = "contact@jatayu.ai"
    SEMANTIC_SCHOLAR_API_KEY: Optional[str] = None
    NCBI_PUBMED_API_KEY: Optional[str] = None
    CROSSREF_MAILTO: str = "contact@jatayu.ai"
    TINYFISH_API_KEY: Optional[str] = None
    IEEE_API_KEY: Optional[str] = None

    # AI / LLM configuration (primary pipeline)
    AI_PROVIDER: str = "auto"  # 'gemini', 'openai', 'groq', 'openrouter', or 'heuristics'
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o"
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"

    # Dedicated optional AI / LLM configuration for Synthesis, Gap Detection & Opportunity Generation
    GAP_AI_PROVIDER: str = "auto"  # 'auto', 'gemini', 'openai', 'groq', 'openrouter', or 'heuristics'
    GAP_GEMINI_API_KEY: Optional[str] = None
    GAP_GEMINI_MODEL: Optional[str] = None
    GAP_OPENAI_API_KEY: Optional[str] = None
    GAP_OPENAI_BASE_URL: Optional[str] = None
    GAP_OPENAI_MODEL: Optional[str] = None

    # Storage
    STORAGE_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "storage")
    UPLOAD_MAX_BYTES: int = 50 * 1024 * 1024  # 50 MB

    @model_validator(mode="after")
    def normalize_cloud_settings(self):
        # Allow POSTGRES_URL to override default local SQLite automatically
        db_url = (self.DATABASE_URL or "").strip()
        pg_url = (self.POSTGRES_URL or "").strip()
        if pg_url and ("sqlite" in db_url or not db_url):
            db_url = pg_url
        if db_url.startswith("postgres://"):
            db_url = "postgresql+asyncpg://" + db_url[len("postgres://"):]
        elif db_url.startswith("postgresql://") and "+asyncpg" not in db_url:
            db_url = "postgresql+asyncpg://" + db_url[len("postgresql://"):]
        self.DATABASE_URL = db_url

        # Ensure storage dirs exist; fall back to system temp dir on read-only containers
        try:
            os.makedirs(os.path.join(self.STORAGE_DIR, "papers"), exist_ok=True)
            os.makedirs(os.path.join(self.STORAGE_DIR, "reports"), exist_ok=True)
        except OSError:
            self.STORAGE_DIR = os.path.join(tempfile.gettempdir(), "jatayu_storage")
            os.makedirs(os.path.join(self.STORAGE_DIR, "papers"), exist_ok=True)
            os.makedirs(os.path.join(self.STORAGE_DIR, "reports"), exist_ok=True)
        return self

    class Config:
        env_file = (
            "backend/.env",
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env"),
            ".env",
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), ".env"),
        )
        case_sensitive = True
        extra = "allow"

settings = Settings()

