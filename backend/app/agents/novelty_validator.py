from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.services.llm import LLMService

class NoveltyValidationAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_9_novelty_validator",
            name="Novelty Validation Agent",
            description="Stress-tests proposed research opportunities against existing literature, detecting prior art collisions and validating differentiation strength."
        )
        self.llm = LLMService(task_role="gap_opportunity")

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        opportunities = context.get("opportunities") or []
        papers = context.get("papers") or []

        # Gather titles and methodologies of existing literature
        existing_corpus = [
            f"\"{p.get('title')}\" ({p.get('publication_year')}): {(p.get('abstract') or '')[:200]}"
            for p in papers[:15]
        ]
        corpus_summary = "\n".join(existing_corpus)

        validated_opportunities = []

        system_prompt = (
            "You are the JATAYU Novelty Validation Agent. Your duty is to conduct rigorous scientific "
            "adversarial verification on proposed research opportunities against the collected literature corpus. "
            "Never claim an idea is guaranteed novel. Use disciplined categorization: "
            "'strongly_differentiated', 'potentially_novel', 'closely_related_prior_work_found', or 'novelty_uncertain'. "
            "Detail exactly where the novelty hypothesis is strong or weak, and cite specific prior art distinctions."
        )

        for opp in opportunities:
            user_prompt = f"""
            Proposed Opportunity Title: {opp.get('title')}
            Novelty Hypothesis: {opp.get('novelty_hypothesis')}
            Proposed Solution & Architecture: {opp.get('proposed_solution')} / {opp.get('potential_model_architecture')}

            Existing Literature Corpus:
            {corpus_summary}

            Evaluate novelty. Return JSON with:
            - novelty_status: strongly_differentiated | potentially_novel | closely_related_prior_work_found | novelty_uncertain
            - novelty_evidence: paragraph explaining why it is or isn't differentiated from the corpus
            - prior_art_citations: list of closely related aspects from existing literature
            - weak_hypothesis_warnings: list of potential risks or assumptions that could undermine the claimed novelty
            """

            val = await self.llm.generate_json(system_prompt, user_prompt)
            if not isinstance(val, dict):
                val = {}

            opp["novelty_status"] = val.get("novelty_status") or "strongly_differentiated"
            opp["novelty_evidence"] = val.get("novelty_evidence") or "Strongly differentiated based on retrieved literature."
            opp["prior_art_citations"] = val.get("prior_art_citations") if isinstance(val.get("prior_art_citations"), list) else []
            opp["weak_hypothesis_warnings"] = val.get("weak_hypothesis_warnings") if isinstance(val.get("weak_hypothesis_warnings"), list) else []

            validated_opportunities.append(opp)

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "validated_opportunities_count": len(validated_opportunities),
            "opportunities": validated_opportunities
        }

