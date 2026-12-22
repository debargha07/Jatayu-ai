import httpx
from typing import List, Dict, Any, Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class OpenAlexClient:
    BASE_URL = "https://api.openalex.org/works"

    def __init__(self, mailto: Optional[str] = None):
        self.mailto = mailto or settings.OPENALEX_EMAIL
        self.headers = {
            "User-Agent": f"JatayuResearchPlatform/1.0 (mailto:{self.mailto})"
        }

    async def search_works(
        self,
        query: str,
        limit: int = 15,
        year_start: Optional[int] = None,
        year_end: Optional[int] = None,
        is_oa: Optional[bool] = None
    ) -> List[Dict[str, Any]]:
        """Search OpenAlex for academic works matching query."""
        params: Dict[str, Any] = {
            "search": query,
            "per_page": min(limit, 50),
            "mailto": self.mailto
        }

        filters = []
        if year_start and year_end:
            filters.append(f"publication_year:{year_start}-{year_end}")
        elif year_start:
            filters.append(f"from_publication_date:{year_start}-01-01")
        if is_oa is True:
            filters.append("is_oa:true")

        if filters:
            params["filter"] = ",".join(filters)

        papers = []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(self.BASE_URL, params=params, headers=self.headers)
                if response.status_code == 200:
                    data = response.json()
                    results = data.get("results", [])
                    for item in results:
                        paper = self._normalize_work(item)
                        if paper:
                            papers.append(paper)
                else:
                    logger.warning(f"OpenAlex returned status code {response.status_code}")
        except Exception as e:
            logger.error(f"Error querying OpenAlex: {e}")

        return papers

    def _normalize_work(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        title = item.get("title")
        if not title:
            return None

        # Authors
        authors = []
        for authorship in item.get("authorships", []):
            author_data = authorship.get("author", {})
            name = author_data.get("display_name")
            if name:
                institutions = authorship.get("institutions", [])
                affiliation = institutions[0].get("display_name") if institutions else None
                authors.append({
                    "name": name,
                    "affiliation": affiliation,
                    "orcid": author_data.get("orcid")
                })

        # Primary location / venue / OA
        primary_location = item.get("primary_location") or {}
        source = primary_location.get("source") or {}
        venue = source.get("display_name")
        landing_page_url = primary_location.get("landing_page_url")
        pdf_url = primary_location.get("pdf_url")
        open_access = item.get("open_access", {})
        is_oa = open_access.get("is_oa", False)
        oa_status = open_access.get("oa_status", "closed")
        if not pdf_url and open_access.get("oa_url"):
            pdf_url = open_access.get("oa_url")

        # Abstract reconstruction from inverted index if present
        abstract = item.get("abstract")
        if not abstract and item.get("abstract_inverted_index"):
            abstract = self._reconstruct_abstract(item["abstract_inverted_index"])

        # DOI clean
        doi = item.get("doi")
        if doi and "doi.org/" in doi:
            doi = doi.split("doi.org/")[-1]

        # Concepts / Keywords
        keywords = []
        for concept in item.get("concepts", [])[:8]:
            c_name = concept.get("display_name")
            if c_name:
                keywords.append(c_name)

        return {
            "doi": doi,
            "title": title.strip(),
            "abstract": abstract.strip() if abstract else None,
            "publication_year": item.get("publication_year"),
            "publication_date": item.get("publication_date"),
            "venue": venue,
            "citation_count": item.get("cited_by_count", 0),
            "primary_source": "OpenAlex",
            "landing_page_url": landing_page_url,
            "pdf_url": pdf_url,
            "is_open_access": is_oa,
            "open_access_status": oa_status,
            "is_review_paper": item.get("type") in ["review", "literature-review"],
            "authors": authors,
            "keywords": keywords,
            "raw_provenance": {
                "id": item.get("id"),
                "retrieval_source": "OpenAlex Works API"
            }
        }

    def _reconstruct_abstract(self, inverted_index: Dict[str, List[int]]) -> str:
        word_positions = []
        for word, positions in inverted_index.items():
            for pos in positions:
                word_positions.append((pos, word))
        word_positions.sort(key=lambda x: x[0])
        return " ".join([word for _, word in word_positions])

