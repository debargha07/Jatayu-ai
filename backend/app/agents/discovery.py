import asyncio
from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.integrations.openalex import OpenAlexClient
from app.integrations.arxiv import ArxivClient
from app.integrations.crossref import CrossrefClient
from app.integrations.pubmed import PubMedClient
from app.integrations.semantic_scholar import SemanticScholarClient
from app.integrations.tinyfish import TinyFishClient
from app.integrations.ieee import IEEEClient
import logging

logger = logging.getLogger(__name__)

class AcademicDiscoveryAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_2_discovery",
            name="Academic Discovery Agent",
            description="Executes distributed multi-query academic searches across OpenAlex, arXiv, Crossref, Semantic Scholar, PubMed, and TinyFish AI Agent."
        )
        self.openalex = OpenAlexClient()
        self.arxiv = ArxivClient()
        self.crossref = CrossrefClient()
        self.pubmed = PubMedClient()
        self.semantic_scholar = SemanticScholarClient()
        self.tinyfish = TinyFishClient()
        self.ieee = IEEEClient()

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        queries = context.get("search_queries", [])
        scope = context.get("scope", {})
        year_start = scope.get("year_start", 2019)
        year_end = scope.get("year_end", 2025)
        preferred_sources = scope.get("preferred_sources", ["OpenAlex", "arXiv", "Crossref"])

        all_retrieved_papers: List[Dict[str, Any]] = []

        # If no queries passed, fallback to topic
        if not queries:
            queries = [{"query": context.get("topic", ""), "target_source": "all"}]

        # Execute searches across configured queries
        for q_obj in queries[:4]:  # Execute up to 4 top queries to be polite to rate limits
            query_str = q_obj.get("query") if isinstance(q_obj, dict) else str(q_obj)
            target = q_obj.get("target_source", "all") if isinstance(q_obj, dict) else "all"

            tasks = []
            if "OpenAlex" in preferred_sources and target in ["all", "openalex"]:
                tasks.append(self.openalex.search_works(query_str, limit=10, year_start=year_start, year_end=year_end))
            if "arXiv" in preferred_sources and target in ["all", "arxiv"]:
                tasks.append(self.arxiv.search(query_str, limit=8, year_start=year_start, year_end=year_end))
            if "Crossref" in preferred_sources and target in ["all", "crossref"]:
                tasks.append(self.crossref.search(query_str, limit=8, year_start=year_start, year_end=year_end))
            if "PubMed" in preferred_sources and target in ["all", "pubmed"]:
                tasks.append(self.pubmed.search(query_str, limit=5, year_start=year_start, year_end=year_end))
            if "Semantic Scholar" in preferred_sources and target in ["all", "semantic_scholar"]:
                tasks.append(self.semantic_scholar.search(query_str, limit=8, year_start=year_start, year_end=year_end))
            if self.tinyfish.is_configured and ("TinyFish" in preferred_sources or target in ["all", "tinyfish"]):
                tasks.append(self.tinyfish.search(query_str, limit=5))
            if self.ieee.is_configured and ("IEEE Xplore" in preferred_sources or "IEEE" in preferred_sources or target in ["all", "ieee"]):
                tasks.append(self.ieee.search(query_str, limit=8, year_start=year_start, year_end=year_end))

            results = await asyncio.gather(*tasks, return_exceptions=True)
            for res in results:
                if isinstance(res, list):
                    all_retrieved_papers.extend(res)
                elif isinstance(res, Exception):
                    logger.warning(f"Discovery search task error: {res}")

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "raw_papers_count": len(all_retrieved_papers),
            "papers": all_retrieved_papers
        }

