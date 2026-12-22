import httpx
from typing import List, Dict, Any, Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class TinyFishClient:
    """Client for TinyFish AI Agent and Search infrastructure (agent.tinyfish.ai)."""
    SEARCH_URL = "https://api.search.tinyfish.ai"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.TINYFISH_API_KEY
        self.headers = {
            "User-Agent": "JatayuResearchPlatform/1.0"
        }
        if self.api_key:
            self.headers["X-API-Key"] = self.api_key

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and len(self.api_key) > 5)

    async def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search the web and scientific repos using TinyFish AI agent search."""
        if not self.is_configured:
            return []

        params = {
            "query": f"{query} academic research paper pdf",
            "limit": min(limit, 20)
        }

        papers = []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(self.SEARCH_URL, params=params, headers=self.headers)
                if response.status_code == 200:
                    data = response.json()
                    results = data.get("results") or data.get("data") or []
                    for item in results:
                        title = item.get("title") or item.get("name")
                        url = item.get("url") or item.get("link")
                        snippet = item.get("snippet") or item.get("description") or ""
                        if title and url:
                            papers.append({
                                "doi": None,
                                "title": title.strip(),
                                "abstract": snippet.strip(),
                                "publication_year": 2024,
                                "venue": "TinyFish Agent Web Discovery",
                                "citation_count": 0,
                                "primary_source": "TinyFish Agent",
                                "landing_page_url": url,
                                "pdf_url": url if url.lower().endswith(".pdf") else None,
                                "is_open_access": True,
                                "open_access_status": "gold" if url.lower().endswith(".pdf") else "unknown",
                                "is_review_paper": "survey" in title.lower() or "review" in title.lower(),
                                "authors": [{"name": "Web Source / Research Group"}],
                                "keywords": ["TinyFish Search", "Web Agent"],
                                "raw_provenance": {
                                    "url": url,
                                    "retrieval_source": "TinyFish AI Agent API"
                                }
                            })
                else:
                    logger.warning(f"TinyFish API returned status code {response.status_code}")
        except Exception as e:
            logger.error(f"Error querying TinyFish API: {e}")

        return papers

