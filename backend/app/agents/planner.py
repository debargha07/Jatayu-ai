from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.services.llm import LLMService

class ResearchPlannerAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_1_planner",
            name="Research Planner Agent",
            description="Decomposes research objective into formal domain ontology, synonyms, and targeted multi-source search queries."
        )
        self.llm = LLMService()

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        print("Inside planner.execute!", flush=True)
        topic = context.get("topic", "")
        domain = context.get("domain", "")
        question = context.get("research_question", "")
        keywords = context.get("keywords", [])

        system_prompt = (
            "You are the JATAYU Research Planner Agent. Your mission is to formulate an exhaustive, "
            "scientifically rigorous search plan for academic literature discovery. Extract key concepts, "
            "generate specialized academic search queries across broad, focused, methodology-comparison, "
            "and research-gap dimensions, and specify clear inclusion/exclusion criteria."
        )

        user_prompt = f"""
        Research Topic: {topic}
        Primary Domain: {domain}
        Research Question: {question}
        User Keywords: {', '.join(keywords) if keywords else 'None specified'}

        Generate structured JSON with:
        - domain: formal scientific field
        - subdomains: list of 3-5 sub-disciplines
        - core_concepts: list of technical concepts and acronym expansions
        - search_queries: list of queries, each with {{ "query": str, "type": "broad"|"focused"|"methodology"|"gap_exploration", "target_source": "all"|"openalex"|"arxiv"|"crossref"|"pubmed" }}
        - inclusion_criteria: list of criteria
        - exclusion_criteria: list of criteria
        """

        plan = await self.llm.generate_json(system_prompt, user_prompt)
        return {
            "status": "success",
            "agent_id": self.agent_id,
            "plan": plan
        }

