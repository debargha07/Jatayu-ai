import httpx
from typing import List, Dict, Any, Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class SemanticScholarClient:
    BASE_URL = "https://api.semanticscholar.org/graph/v1/paper/search"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.SEMANTIC_SCHOLAR_API_KEY
        self.headers = {
            "User-Agent": "JatayuResearchPlatform/1.0"
        }
        if self.api_key:
            self.headers["x-api-key"] = self.api_key

    async def search(
        self,
        query: str,
        limit: int = 15,
        year_start: Optional[int] = None,
        year_end: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Search Semantic Scholar academic graph."""
        fields = "title,abstract,authors,year,citationCount,venue,openAccessPdf,externalIds,url,publicationDate"
        params: Dict[str, Any] = {
            "query": query,
            "limit": min(limit, 25),
            "fields": fields
        }

        if year_start and year_end:
            params["year"] = f"{year_start}-{year_end}"
        elif year_start:
            params["year"] = f"{year_start}-"

        papers = []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(self.BASE_URL, params=params, headers=self.headers)
                if response.status_code == 200:
                    data = response.json()
                    items = data.get("data", [])
                    for item in items:
                        paper = self._normalize_item(item)
                        if paper:
                            papers.append(paper)
                elif response.status_code == 429:
                    logger.warning("Semantic Scholar rate limited (HTTP 429). Proceeding with other active providers.")
                else:
                    logger.warning(f"Semantic Scholar returned status code {response.status_code}")
        except Exception as e:
            logger.error(f"Error querying Semantic Scholar: {e}")

        return papers

    def _normalize_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        title = item.get("title")
        if not title:
            return None

        # Authors
        authors = []
        for author in item.get("authors", []):
            name = author.get("name")
            if name:
                authors.append({"name": name, "affiliation": None, "orcid": None})

        # External IDs
        ext_ids = item.get("externalIds") or {}
        doi = ext_ids.get("DOI")

        oa_pdf = item.get("openAccessPdf") or {}
        pdf_url = oa_pdf.get("url")
        is_oa = bool(pdf_url)

        return {
            "doi": doi,
            "title": title.strip(),
            "abstract": item.get("abstract"),
            "publication_year": item.get("year"),
            "publication_date": item.get("publicationDate"),
            "venue": item.get("venue"),
            "citation_count": item.get("citationCount", 0),
            "primary_source": "Semantic Scholar",
            "landing_page_url": item.get("url"),
            "pdf_url": pdf_url,
            "is_open_access": is_oa,
            "open_access_status": "gold" if is_oa else "unknown",
            "is_review_paper": "review" in title.lower() or "survey" in title.lower(),
            "authors": authors,
            "keywords": [],
            "raw_provenance": {
                "paperId": item.get("paperId"),
                "retrieval_source": "Semantic Scholar Graph API"
            }
        }

