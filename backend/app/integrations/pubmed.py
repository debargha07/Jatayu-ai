import httpx
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class PubMedClient:
    ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

    async def search(
        self,
        query: str,
        limit: int = 15,
        year_start: Optional[int] = None,
        year_end: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Search PubMed via NCBI Entrez e-utils."""
        search_term = query
        if year_start and year_end:
            search_term += f" AND ({year_start}[pdat] : {year_end}[pdat])"
        elif year_start:
            search_term += f" AND ({year_start}[pdat] : 3000[pdat])"

        params = {
            "db": "pubmed",
            "term": search_term,
            "retmax": min(limit, 25),
            "retmode": "json"
        }

        papers = []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # 1. Search for IDs
                res = await client.get(self.ESEARCH_URL, params=params)
                if res.status_code != 200:
                    return []
                data = res.json()
                id_list = data.get("esearchresult", {}).get("idlist", [])
                if not id_list:
                    return []

                # 2. Fetch summaries for IDs
                summary_params = {
                    "db": "pubmed",
                    "id": ",".join(id_list),
                    "retmode": "json"
                }
                sum_res = await client.get(self.ESUMMARY_URL, params=summary_params)
                if sum_res.status_code != 200:
                    return []

                sum_data = sum_res.json().get("result", {})
                for pmid in id_list:
                    doc = sum_data.get(pmid)
                    if not doc or not doc.get("title"):
                        continue

                    # Extract DOI
                    doi = None
                    for article_id in doc.get("articleids", []):
                        if article_id.get("idtype") == "doi":
                            doi = article_id.get("value")
                            break

                    # Authors
                    authors = []
                    for author in doc.get("authors", []):
                        name = author.get("name")
                        if name:
                            authors.append({"name": name, "affiliation": None, "orcid": None})

                    # Pub date
                    pub_date = doc.get("pubdate", "")
                    pub_year = None
                    if pub_date and len(pub_date) >= 4:
                        try:
                            pub_year = int(pub_date[:4])
                        except ValueError:
                            pass

                    landing_page = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                    title = doc.get("title", "").strip().rstrip(".")

                    papers.append({
                        "doi": doi,
                        "title": title,
                        "abstract": None,  # PubMed esummary does not return full abstract; efetch is large XML
                        "publication_year": pub_year,
                        "publication_date": pub_date,
                        "venue": doc.get("source"),
                        "citation_count": 0,
                        "primary_source": "PubMed",
                        "landing_page_url": landing_page,
                        "pdf_url": None,
                        "is_open_access": False,
                        "open_access_status": "unknown",
                        "is_review_paper": "review" in title.lower() or "meta-analysis" in title.lower(),
                        "authors": authors,
                        "keywords": [],
                        "raw_provenance": {
                            "pmid": pmid,
                            "retrieval_source": "PubMed NCBI Entrez API"
                        }
                    })
        except Exception as e:
            logger.error(f"Error querying PubMed: {e}")

        return papers

