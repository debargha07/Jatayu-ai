from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.services.llm import LLMService

class ResearchOpportunityGeneratorAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_8_opportunity_generator",
            name="Research Opportunity Generator",
            description="Transforms substantiated research gaps into viable, multi-tiered research proposals with transparent feasibility scoring."
        )
        self.llm = LLMService()

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        gaps = context.get("gaps", [])
        scope = context.get("scope", {})
        topic = context.get("topic", "")

        # Extract user constraints
        compute = scope.get("computational_resources", "single_gpu")
        time_months = scope.get("time_available_months", 6)
        experience = scope.get("research_experience", "intermediate")

        gaps_summary = "\n".join([f"- Gap: {g.get('title')} ({g.get('category')}): {g.get('description')}" for g in gaps[:4]])

        system_prompt = (
            "You are the JATAYU Research Opportunity Generator. Generate three actionable research proposals "
            "directly derived from the identified literature gaps, tailored across three implementation levels: "
            "1. Beginner-friendly (manageable undergraduate/masters project, low compute overhead, quick baseline validation) "
            "2. Intermediate research (standard peer-reviewed conference paper, robust empirical benchmarking, domain adaptation) "
            "3. Advanced research (PhD dissertation tier, theoretical/architectural paradigm shift, causal/neuro-symbolic integration).\n"
            "Include transparent multi-dimensional scoring between 0.0 and 1.0 for: gap_strength_score, novelty_score, "
            "feasibility_score, significance_score, and resource_compatibility_score."
        )

        user_prompt = f"""
        Research Topic: {topic}
        Identified Gaps:
        {gaps_summary}

        User Resource Constraints:
        - Compute: {compute}
        - Time Available: {time_months} months
        - Experience Level: {experience}

        Generate structured JSON with an 'opportunities' array containing exactly 3 proposals (beginner, intermediate, advanced).
        Include all fields: title, implementation_level, implementation_complexity, research_problem, motivation,
        novelty_hypothesis, proposed_solution, suggested_methodology, potential_model_architecture,
        suitable_datasets, required_tools, experimental_design, baselines_for_comparison, evaluation_metrics,
        expected_contribution, estimated_timeline_months, resource_requirements, potential_risks,
        gap_strength_score, novelty_score, feasibility_score, significance_score, resource_compatibility_score,
        overall_score, scoring_rationale.
        """

        result = await self.llm.generate_json(system_prompt, user_prompt)
        raw_opps = result.get("opportunities", [])

        # Assign gap reference if available
        for i, opp in enumerate(raw_opps):
            if i < len(gaps):
                opp["gap_id"] = gaps[i].get("id")
                opp["gap_title"] = gaps[i].get("title")

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "total_opportunities_generated": len(raw_opps),
            "opportunities": raw_opps
        }

