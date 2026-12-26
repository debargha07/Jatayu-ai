import asyncio
from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.services.llm import LLMService

class IndividualPaperAnalyzerAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_5_analyzer",
            name="Individual Paper Analysis Agent",
            description="Performs in-depth decomposition of each collected paper across 17 structured scientific dimensions."
        )
        self.llm = LLMService()

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        papers = context.get("papers", [])
        analyzed_papers = []

        system_prompt = (
            "You are the JATAYU Paper Analysis Agent. Analyze the academic paper provided and return flat JSON. "
            "Include these 17 keys directly at the top level of the JSON object: "
            "research_problem, research_objectives, research_motivation, research_hypothesis, "
            "research_methodology, proposed_model, dataset, sample_size, experimental_setup, reproducibility_info "
            "(each MUST be a plain concise string, NEVER an object with dimension/value keys), "
            "evaluation_metrics, major_findings, limitations, future_work, claimed_contributions, research_assumptions "
            "(each MUST be a JSON array of plain concise strings), and performance_results (a JSON object). "
            "Also include evidence_citations (JSON object). Never fabricate claims or metrics not supported by the text."
        )

        sem = asyncio.Semaphore(2)

        async def _analyze_one(p: Dict[str, Any]) -> Dict[str, Any]:
            title = p.get("title", "")
            abstract = p.get("abstract") or ""
            full_text_sample = p.get("full_text_extracted", "")[:4000] if p.get("is_full_text_available") else ""
            scope_mode = "full_text" if p.get("is_full_text_available") else "abstract_only"

            user_prompt = f"""
            Title: {title}
            Venue: {p.get('venue')} ({p.get('publication_year')})
            Abstract: {abstract}
            Full Text Excerpt (if accessible): {full_text_sample}
            Analysis Scope: {scope_mode}

            Extract all 17 dimensions as JSON.
            """

            async with sem:
                analysis_data = await self.llm.generate_json(system_prompt, user_prompt)
            analysis_data["analysis_scope"] = scope_mode
            p["analysis"] = analysis_data
            return p

        analyzed_papers = list(await asyncio.gather(*[_analyze_one(p) for p in papers]))

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "total_analyzed": len(analyzed_papers),
            "papers": analyzed_papers
        }

