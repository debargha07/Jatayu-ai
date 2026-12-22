import httpx
from typing import List, Dict, Any, Optional
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class CrossrefClient:
    BASE_URL = "https://api.crossref.org/works"

    def __init__(self, mailto: Optional[str] = None):
        self.mailto = mailto or settings.CROSSREF_MAILTO
        self.headers = {
            "User-Agent": f"JatayuResearchPlatform/1.0 (mailto:{self.mailto})"
        }

    async def search(
        self,
        query: str,
        limit: int = 15,
        year_start: Optional[int] = None,
        year_end: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Search Crossref for published works."""
        params: Dict[str, Any] = {
            "query": query,
            "rows": min(limit, 30),
            "mailto": self.mailto
        }

        filters = []
        if year_start and year_end:
            filters.append(f"from-pub-date:{year_start}-01-01,until-pub-date:{year_end}-12-31")
        elif year_start:
            filters.append(f"from-pub-date:{year_start}-01-01")

        if filters:
            params["filter"] = ",".join(filters)

        papers = []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(self.BASE_URL, params=params, headers=self.headers)
                if response.status_code == 200:
                    data = response.json()
                    items = data.get("message", {}).get("items", [])
                    for item in items:
                        paper = self._normalize_item(item)
                        if paper:
                            papers.append(paper)
        except Exception as e:
            logger.error(f"Error querying Crossref: {e}")

        return papers

    def _normalize_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        titles = item.get("title", [])
        if not titles or not titles[0]:
            return None
        title = titles[0].strip()

        # Authors
        authors = []
        for author in item.get("author", []):
            given = author.get("given", "")
            family = author.get("family", "")
            name = f"{given} {family}".strip() if (given or family) else author.get("name")
            if name:
                affiliations = author.get("affiliation", [])
                aff_name = affiliations[0].get("name") if affiliations else None
                orcid = author.get("ORCID")
                authors.append({
                    "name": name,
                    "affiliation": aff_name,
                    "orcid": orcid
                })

        # Publication year
        pub_year = None
        published = item.get("published-print") or item.get("published-online") or item.get("created")
        if published:
            parts = published.get("date-parts", [[]])[0]
            if parts:
                pub_year = parts[0]

        # Venue
        container = item.get("container-title", [])
        venue = container[0] if container else None

        # DOI
        doi = item.get("DOI")
        landing_page = item.get("URL") or (f"https://doi.org/{doi}" if doi else None)

        # PDF or link
        pdf_url = None
        for link in item.get("link", []):
            if link.get("content-type") == "application/pdf":
                pdf_url = link.get("URL")
                break

        citation_count = item.get("is-referenced-by-count", 0)

        return {
            "doi": doi,
            "title": title,
            "abstract": item.get("abstract"),  # Note: Crossref sometimes provides JATS XML abstracts
            "publication_year": pub_year,
            "publication_date": f"{pub_year}-01-01" if pub_year else None,
            "venue": venue,
            "citation_count": citation_count,
            "primary_source": "Crossref",
            "landing_page_url": landing_page,
            "pdf_url": pdf_url,
            "is_open_access": bool(pdf_url),
            "open_access_status": "gold" if pdf_url else "unknown",
            "is_review_paper": "review" in title.lower() or "survey" in title.lower(),
            "authors": authors,
            "keywords": item.get("subject", [])[:6],
            "raw_provenance": {
                "doi": doi,
                "retrieval_source": "Crossref Works API"
            }
        }

