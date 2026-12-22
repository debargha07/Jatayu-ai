import httpx
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
import logging
import re

logger = logging.getLogger(__name__)

class ArxivClient:
    BASE_URL = "https://export.arxiv.org/api/query"

    def __init__(self):
        self.headers = {
            "User-Agent": "JatayuAcademicResearchPlatform/1.0 (mailto:contact@jatayu.ai)"
        }

    async def search(
        self,
        query: str,
        limit: int = 15,
        year_start: Optional[int] = None,
        year_end: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Search arXiv for preprints and papers matching query."""
        clean_q = re.sub(r'[^\w\s-]', ' ', query).strip()
        formatted_query = f"all:{clean_q}"
        
        params = {
            "search_query": formatted_query,
            "start": 0,
            "max_results": min(limit, 30),
            "sortBy": "relevance",
            "sortOrder": "descending"
        }

        papers = []
        try:
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                response = await client.get(self.BASE_URL, params=params, headers=self.headers)
                if response.status_code == 200:
                    papers = self._parse_arxiv_atom(response.text, year_start, year_end)
                else:
                    logger.warning(f"arXiv API returned status code {response.status_code}")
        except Exception as e:
            logger.error(f"Error querying arXiv: {e}")

        return papers

    def _parse_arxiv_atom(self, xml_text: str, year_start: Optional[int], year_end: Optional[int]) -> List[Dict[str, Any]]:
        papers = []
        try:
            # Namespaces in arXiv Atom feed
            ns = {
                "atom": "http://www.w3.org/2005/Atom",
                "arxiv": "http://arxiv.org/schemas/atom"
            }
            root = ET.fromstring(xml_text)
            entries = root.findall("atom:entry", ns)

            for entry in entries:
                title_elem = entry.find("atom:title", ns)
                if title_elem is None or not title_elem.text:
                    continue
                title = re.sub(r'\s+', ' ', title_elem.text).strip()

                id_elem = entry.find("atom:id", ns)
                raw_id = id_elem.text if id_elem is not None else ""
                # arXiv ID e.g. http://arxiv.org/abs/2301.07094v1
                arxiv_id = raw_id.split("/abs/")[-1] if "/abs/" in raw_id else raw_id

                summary_elem = entry.find("atom:summary", ns)
                abstract = re.sub(r'\s+', ' ', summary_elem.text).strip() if summary_elem is not None and summary_elem.text else ""

                published_elem = entry.find("atom:published", ns)
                pub_date = published_elem.text if published_elem is not None else ""
                pub_year = None
                if pub_date and len(pub_date) >= 4:
                    try:
                        pub_year = int(pub_date[:4])
                    except ValueError:
                        pass

                # Year filtering if requested
                if pub_year:
                    if year_start and pub_year < year_start:
                        continue
                    if year_end and pub_year > year_end:
                        continue

                # Authors
                authors = []
                for author_elem in entry.findall("atom:author", ns):
                    name_elem = author_elem.find("atom:name", ns)
                    if name_elem is not None and name_elem.text:
                        authors.append({
                            "name": name_elem.text.strip(),
                            "affiliation": None,
                            "orcid": None
                        })

                # PDF link
                pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else None
                landing_page = f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else raw_id

                # DOI if available
                doi_elem = entry.find("arxiv:doi", ns)
                doi = doi_elem.text.strip() if doi_elem is not None and doi_elem.text else None

                # Categories / Keywords
                keywords = []
                for cat in entry.findall("atom:category", ns):
                    term = cat.attrib.get("term")
                    if term:
                        keywords.append(term)

                is_review = "review" in title.lower() or "survey" in title.lower()

                papers.append({
                    "doi": doi,
                    "title": title,
                    "abstract": abstract,
                    "publication_year": pub_year,
                    "publication_date": pub_date[:10] if pub_date else None,
                    "venue": "arXiv preprint",
                    "citation_count": 0,  # arXiv feed doesn't include live citation counts
                    "primary_source": "arXiv",
                    "landing_page_url": landing_page,
                    "pdf_url": pdf_url,
                    "is_open_access": True,
                    "open_access_status": "green",
                    "is_review_paper": is_review,
                    "authors": authors,
                    "keywords": keywords[:6],
                    "raw_provenance": {
                        "arxiv_id": arxiv_id,
                        "retrieval_source": "arXiv API"
                    }
                })
        except Exception as e:
            logger.error(f"Error parsing arXiv XML: {e}")

        return papers
