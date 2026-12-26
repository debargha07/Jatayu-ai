from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.core.config import settings
from app.api.deps import get_current_user
from app.models.user import User
import os

router = APIRouter(prefix="/settings", tags=["System & User Settings"])

class APIKeysUpdate(BaseModel):
    tinyfish_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    gap_gemini_api_key: Optional[str] = None
    gap_openai_api_key: Optional[str] = None
    gap_openai_base_url: Optional[str] = None
    gap_openai_model: Optional[str] = None

@router.get("/status")
async def get_settings_status(user: User = Depends(get_current_user)):
    """Return status of configured API keys and integrations."""
    return {
        "tinyfish_configured": bool(settings.TINYFISH_API_KEY and len(settings.TINYFISH_API_KEY) > 5),
        "ieee_configured": bool(settings.IEEE_API_KEY and len(settings.IEEE_API_KEY) > 5),
        "gemini_configured": bool(settings.GEMINI_API_KEY and len(settings.GEMINI_API_KEY) > 5),
        "openai_configured": bool(settings.OPENAI_API_KEY and len(settings.OPENAI_API_KEY) > 5),
        "gap_analysis_dedicated_configured": bool(
            (settings.GAP_GEMINI_API_KEY and len(settings.GAP_GEMINI_API_KEY) > 5)
            or (settings.GAP_OPENAI_API_KEY and len(settings.GAP_OPENAI_API_KEY) > 5)
        ),
        "openalex_active": True,
        "arxiv_active": True,
        "crossref_active": True,
        "pubmed_active": True,
        "semantic_scholar_active": True,
    }

@router.post("/keys")
async def update_api_keys(req: APIKeysUpdate, user: User = Depends(get_current_user)):
    """Update runtime and persisted API keys."""
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
    
    # Read existing env lines if file exists
    existing_lines = []
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            existing_lines = f.readlines()

    env_dict = {}
    for line in existing_lines:
        line_s = line.strip()
        if line_s and not line_s.startswith("#") and "=" in line_s:
            k, v = line_s.split("=", 1)
            env_dict[k.strip()] = v.strip().strip('"').strip("'")

    if req.tinyfish_api_key is not None:
        settings.TINYFISH_API_KEY = req.tinyfish_api_key.strip()
        env_dict["TINYFISH_API_KEY"] = req.tinyfish_api_key.strip()

    if req.gemini_api_key is not None:
        settings.GEMINI_API_KEY = req.gemini_api_key.strip()
        env_dict["GEMINI_API_KEY"] = req.gemini_api_key.strip()

    if req.openai_api_key is not None:
        settings.OPENAI_API_KEY = req.openai_api_key.strip()
        env_dict["OPENAI_API_KEY"] = req.openai_api_key.strip()

    if req.gap_gemini_api_key is not None:
        settings.GAP_GEMINI_API_KEY = req.gap_gemini_api_key.strip()
        env_dict["GAP_GEMINI_API_KEY"] = req.gap_gemini_api_key.strip()

    if req.gap_openai_api_key is not None:
        settings.GAP_OPENAI_API_KEY = req.gap_openai_api_key.strip()
        env_dict["GAP_OPENAI_API_KEY"] = req.gap_openai_api_key.strip()

    if req.gap_openai_base_url is not None:
        settings.GAP_OPENAI_BASE_URL = req.gap_openai_base_url.strip()
        env_dict["GAP_OPENAI_BASE_URL"] = req.gap_openai_base_url.strip()

    if req.gap_openai_model is not None:
        settings.GAP_OPENAI_MODEL = req.gap_openai_model.strip()
        env_dict["GAP_OPENAI_MODEL"] = req.gap_openai_model.strip()

    # Write back to .env
    with open(env_path, "w", encoding="utf-8") as f:
        for k, v in env_dict.items():
            f.write(f'{k}="{v}"\n')

    return {
        "status": "success",
        "message": "API keys updated and persisted successfully",
        "tinyfish_configured": bool(settings.TINYFISH_API_KEY and len(settings.TINYFISH_API_KEY) > 5),
        "gemini_configured": bool(settings.GEMINI_API_KEY and len(settings.GEMINI_API_KEY) > 5),
        "openai_configured": bool(settings.OPENAI_API_KEY and len(settings.OPENAI_API_KEY) > 5),
        "gap_analysis_dedicated_configured": bool(
            (settings.GAP_GEMINI_API_KEY and len(settings.GAP_GEMINI_API_KEY) > 5)
            or (settings.GAP_OPENAI_API_KEY and len(settings.GAP_OPENAI_API_KEY) > 5)
        ),
    }

