from typing import List, Optional
from fastapi import APIRouter, Query
from app.integrations.openalex import OpenAlexClient
from app.integrations.arxiv import ArxivClient
from app.integrations.crossref import CrossrefClient
from app.integrations.semantic_scholar import SemanticScholarClient
from app.integrations.pubmed import PubMedClient
from app.integrations.tinyfish import TinyFishClient
from app.integrations.ieee import IEEEClient

router = APIRouter(prefix="/discover", tags=["Academic Literature Discovery"])

openalex_client = OpenAlexClient()
arxiv_client = ArxivClient()
crossref_client = CrossrefClient()
semantic_scholar_client = SemanticScholarClient()
pubmed_client = PubMedClient()
tinyfish_client = TinyFishClient()
ieee_client = IEEEClient()

@router.get("")
async def discover_academic_papers(
    q: str = Query(..., description="Academic query, topic, or DOI"),
    source: Optional[str] = Query("all", description="Source: all, openalex, arxiv, crossref, semantic_scholar, pubmed, tinyfish, ieee"),
    limit: Optional[int] = Query(15, ge=1, le=50),
    year_start: Optional[int] = Query(None),
    year_end: Optional[int] = Query(None)
):
    """Direct multi-source academic discovery interface."""
    results = []

    if source in ["all", "openalex"]:
        try:
            oa_results = await openalex_client.search_works(q, limit=limit, year_start=year_start, year_end=year_end)
            results.extend(oa_results)
        except Exception:
            pass

    if source in ["all", "arxiv"]:
        try:
            ar_results = await arxiv_client.search(q, limit=limit, year_start=year_start, year_end=year_end)
            results.extend(ar_results)
        except Exception:
            pass

    if source in ["all", "crossref"]:
        try:
            cr_results = await crossref_client.search(q, limit=limit, year_start=year_start, year_end=year_end)
            results.extend(cr_results)
        except Exception:
            pass

    if source in ["all", "semantic_scholar"]:
        try:
            ss_results = await semantic_scholar_client.search(q, limit=limit, year_start=year_start, year_end=year_end)
            results.extend(ss_results)
        except Exception:
            pass

    if source in ["all", "pubmed"]:
        try:
            pm_results = await pubmed_client.search(q, limit=limit, year_start=year_start, year_end=year_end)
            results.extend(pm_results)
        except Exception:
            pass

    if (source in ["all", "tinyfish"] or source == "tinyfish") and tinyfish_client.is_configured:
        try:
            tf_results = await tinyfish_client.search(q, limit=limit)
            results.extend(tf_results)
        except Exception:
            pass

    if source in ["all", "ieee"] and ieee_client.is_configured:
        try:
            ieee_results = await ieee_client.search(q, limit=limit, year_start=year_start, year_end=year_end)
            results.extend(ieee_results)
        except Exception:
            pass

    # Basic deduplication
    seen = set()
    deduped = []
    for r in results:
        key = r.get("doi") or r.get("title", "").lower().strip()
        if key not in seen:
            seen.add(key)
            deduped.append(r)

    return {
        "query": q,
        "source": source,
        "total_results": len(deduped),
        "results": deduped[:limit]
    }

