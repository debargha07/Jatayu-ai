import re
from typing import Dict, Any, List
from app.agents.base import BaseAgent

class PaperRankingAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_3_ranking",
            name="Paper Ranking and Collection Agent",
            description="Deduplicates literature by canonical DOI and title similarity, evaluates semantic relevance, and prioritizes foundational works."
        )

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        raw_papers = context.get("raw_papers") or []
        topic = (context.get("topic") or "").lower()
        question = (context.get("research_question") or "").lower()
        scope = context.get("scope") or {}
        max_papers = scope.get("max_papers", 30)
        min_relevance = scope.get("min_relevance_score", 0.5)

        # 1. Deduplication by DOI and normalized title
        seen_dois = set()
        seen_titles = set()
        unique_papers: List[Dict[str, Any]] = []

        for p in raw_papers:
            doi = p.get("doi")
            title = (p.get("title") or "").strip()
            norm_title = re.sub(r'[^\w\s]', '', title.lower()).strip()

            if doi and doi.lower() in seen_dois:
                continue
            if norm_title in seen_titles:
                continue

            if doi:
                seen_dois.add(doi.lower())
            if norm_title:
                seen_titles.add(norm_title)

            unique_papers.append(p)

        # 2. Relevance Scoring
        topic_words = set(re.findall(r'\w+', topic))
        question_words = set(re.findall(r'\w+', question)) if question else set()
        target_vocab = topic_words.union(question_words)

        ranked_papers = []
        for p in unique_papers:
            title_text = (p.get("title") or "").lower()
            abstract_text = (p.get("abstract") or "").lower()
            combined_text = f"{title_text} {abstract_text}"

            # Calculate keyword overlap
            matched_words = [w for w in target_vocab if len(w) > 3 and w in combined_text]
            overlap_ratio = len(matched_words) / max(len(target_vocab), 1)

            # Citation boost
            citations = p.get("citation_count") or 0
            citation_boost = min(citations / 200.0, 0.25)

            # Recency boost
            pub_year = p.get("publication_year") or 2020
            recency_boost = 0.15 if pub_year >= 2022 else (0.1 if pub_year >= 2020 else 0.05)

            # Open Access boost
            oa_boost = 0.05 if p.get("is_open_access") else 0.0

            # Base relevance
            base_score = 0.5 + (overlap_ratio * 0.4)
            relevance = min(base_score + citation_boost + recency_boost + oa_boost, 0.99)

            is_foundational = citations >= 50 or (pub_year <= 2021 and citations >= 25)
            is_review = p.get("is_review_paper", False) or "review" in title_text or "survey" in title_text

            p["relevance_score"] = round(relevance, 3)
            p["is_foundational"] = is_foundational
            p["is_review_paper"] = is_review
            p["relevance_rationale"] = (
                f"Matched {len(matched_words)} key concepts. Citation index: {citations}. "
                f"{'Identified as foundational benchmark' if is_foundational else 'Contemporary peer study'}."
            )

            if relevance >= min_relevance:
                ranked_papers.append(p)

        # Sort by relevance descending, break ties with citations
        ranked_papers.sort(key=lambda x: (x.get("relevance_score", 0), x.get("citation_count", 0)), reverse=True)
        final_selection = ranked_papers[:max_papers]

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "deduplicated_count": len(unique_papers),
            "selected_count": len(final_selection),
            "papers": final_selection
        }

