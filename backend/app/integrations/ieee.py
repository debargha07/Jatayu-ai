import httpx
from typing import List, Dict, Any, Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class IEEEClient:
    """Official IEEE Xplore REST API client (developer.ieee.org)."""

    BASE_URL = "https://ieeexploreapi.ieee.org/api/v1/search/articles"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = (api_key or settings.IEEE_API_KEY or "").strip()

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and len(self.api_key) > 5)

    async def search(
        self,
        query: str,
        limit: int = 15,
        year_start: Optional[int] = None,
        year_end: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Query the official IEEE Xplore Articles API using IEEE_API_KEY."""
        if not self.is_configured:
            logger.info("IEEE_API_KEY not configured in .env; skipping IEEE Xplore direct query.")
            return []

        params: Dict[str, Any] = {
            "apikey": self.api_key,
            "format": "json",
            "max_records": min(max(limit, 1), 25),
            "start_record": 1,
            "querytext": query,
            "sort_field": "article_number",
            "sort_order": "desc",
        }
        if year_start:
            params["start_year"] = year_start
        if year_end:
            params["end_year"] = year_end

        papers: List[Dict[str, Any]] = []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(
                    self.BASE_URL,
                    params=params,
                    headers={"User-Agent": "JatayuResearchPlatform/1.0"},
                )
                if response.status_code == 200:
                    data = response.json()
                    for item in data.get("articles") or []:
                        normalized = self._normalize_item(item)
                        if normalized:
                            papers.append(normalized)
                elif response.status_code in (401, 403):
                    logger.warning("IEEE Xplore API key rejected or unauthorized (HTTP %s).", response.status_code)
                elif response.status_code == 429:
                    logger.warning("IEEE Xplore API rate limit reached (HTTP 429).")
                else:
                    logger.warning("IEEE Xplore API returned status %s", response.status_code)
        except Exception as e:
            logger.error(f"Error querying IEEE Xplore API: {e}")

        return papers

    def _normalize_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        title = (item.get("title") or "").strip()
        if not title:
            return None

        # Authors may arrive under {"authors": [...]} or directly as a list
        authors_raw = item.get("authors")
        if isinstance(authors_raw, dict):
            author_list = authors_raw.get("authors") or []
        elif isinstance(authors_raw, list):
            author_list = authors_raw
        else:
            author_list = []

        authors = []
        for a in author_list:
            if isinstance(a, dict) and a.get("full_name"):
                authors.append({
                    "name": a["full_name"],
                    "affiliation": a.get("affiliation"),
                    "orcid": None,
                })

        # Keywords / IEEE index terms
        keywords: List[str] = []
        index_terms = item.get("index_terms") or {}
        if isinstance(index_terms, dict):
            for group_key in ("ieee_terms", "author_terms"):
                group = index_terms.get(group_key) or {}
                if isinstance(group, dict):
                    keywords.extend(group.get("terms") or [])
        keywords = list(dict.fromkeys([str(k) for k in keywords if k]))[:10]

        pub_year = item.get("publication_year")
        try:
            pub_year = int(pub_year) if pub_year is not None else None
        except (TypeError, ValueError):
            pub_year = None

        access_type = str(item.get("access_type") or "").upper()
        is_oa = access_type == "OPEN_ACCESS"
        pdf_url = item.get("pdf_url") if is_oa else None

        return {
            "doi": item.get("doi"),
            "title": title,
            "abstract": item.get("abstract"),
            "publication_year": pub_year,
            "publication_date": item.get("publication_date"),
            "venue": item.get("publication_title") or "IEEE Xplore",
            "citation_count": int(item.get("citing_paper_count") or 0),
            "primary_source": "IEEE Xplore",
            "landing_page_url": item.get("html_url"),
            "pdf_url": pdf_url,
            "is_open_access": is_oa,
            "open_access_status": "gold" if is_oa else "closed",
            "is_review_paper": "review" in title.lower() or "survey" in title.lower(),
            "authors": authors,
            "keywords": keywords,
            "raw_provenance": {
                "article_number": item.get("article_number"),
                "access_type": access_type or "UNKNOWN",
                "retrieval_source": "IEEE Xplore REST API v1",
            },
        }

