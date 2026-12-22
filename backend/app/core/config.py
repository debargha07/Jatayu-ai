from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field
import os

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

    # AI / LLM configuration
    AI_PROVIDER: str = "auto"  # 'gemini', 'openai', or 'heuristics'
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o"
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # Storage
    STORAGE_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "storage")
    UPLOAD_MAX_BYTES: int = 50 * 1024 * 1024  # 50 MB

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

# Ensure storage directories exist
os.makedirs(os.path.join(settings.STORAGE_DIR, "papers"), exist_ok=True)
os.makedirs(os.path.join(settings.STORAGE_DIR, "reports"), exist_ok=True)

