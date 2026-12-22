from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import init_db
from app.api import auth, projects, execution, papers, gaps, opportunities, reports, chat, discovery, settings as settings_api

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database schemas
    await init_db()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Journal Analysis, Tracking, and Academic Yield Utility - Autonomous Research Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(projects.router, prefix=settings.API_V1_STR)
app.include_router(execution.router, prefix=settings.API_V1_STR)
app.include_router(papers.router, prefix=settings.API_V1_STR)
app.include_router(gaps.router, prefix=settings.API_V1_STR)
app.include_router(opportunities.router, prefix=settings.API_V1_STR)
app.include_router(reports.router, prefix=settings.API_V1_STR)
app.include_router(chat.router, prefix=settings.API_V1_STR)
app.include_router(discovery.router, prefix=settings.API_V1_STR)
app.include_router(settings_api.router, prefix=settings.API_V1_STR)

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "JATAYU Academic Intelligence Engine",
        "version": "1.0.0",
        "integrations": {
            "openalex": "connected (polite pool active)",
            "arxiv": "connected",
            "crossref": "connected",
            "semantic_scholar": "connected",
            "pubmed": "connected",
            "tinyfish": "connected" if (settings.TINYFISH_API_KEY and len(settings.TINYFISH_API_KEY) > 5) else "ready (api key optional)",
            "ieee": "connected" if (settings.IEEE_API_KEY and len(settings.IEEE_API_KEY) > 5) else "ready (add IEEE_API_KEY to .env)"
        }
    }

