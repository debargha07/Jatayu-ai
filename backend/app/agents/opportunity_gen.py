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
        self.llm = LLMService(task_role="gap_opportunity")

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        gaps = context.get("gaps") or []
        papers = context.get("papers") or []
        scope = context.get("scope") or {}
        topic = context.get("topic") or ""
        question = context.get("research_question") or ""

        # Extract user constraints
        compute = scope.get("computational_resources") or "single_gpu"
        time_months = scope.get("time_available_months") or 6
        experience = scope.get("research_experience") or "intermediate"

        gaps_summary = "\n".join([
            f"- Gap: {g.get('title') or 'Gap'} ({g.get('category') or 'General'}): {g.get('description') or ''}"
            for g in gaps[:4] if isinstance(g, dict)
        ])

        def _unwrap_val(val: Any) -> str:
            if val is None:
                return ""
            if isinstance(val, dict):
                return str(val.get("value") or val.get("description") or val.get("text") or val.get("summary") or "")
            if isinstance(val, list):
                return ", ".join(_unwrap_val(x) for x in val if x is not None)
            return str(val)

        methods, datasets, metrics, titles = [], [], [], []
        for p in papers[:8]:
            if p.get("title"):
                titles.append(str(p.get("title"))[:100])
            an = p.get("analysis") or {}
            m = _unwrap_val(an.get("proposed_model") or an.get("research_methodology"))
            if m and "unspecified" not in m.lower():
                methods.append(m[:120])
            d = _unwrap_val(an.get("dataset"))
            if d and "not explicitly" not in d.lower() and "unspecified" not in d.lower():
                datasets.append(d[:120])
            raw_metrics = an.get("evaluation_metrics") or []
            if isinstance(raw_metrics, list):
                for mt in raw_metrics:
                    s_mt = _unwrap_val(mt)
                    if s_mt and "Task-specific" not in s_mt:
                        metrics.append(s_mt)
            elif raw_metrics:
                metrics.append(_unwrap_val(raw_metrics))

        corpus_methods = "; ".join(list(dict.fromkeys(methods))[:6]) or "Extracted study approaches"
        corpus_datasets = "; ".join(list(dict.fromkeys(datasets))[:5]) or "Study benchmarks from corpus"
        corpus_metrics = ", ".join(list(dict.fromkeys(metrics))[:6]) or "Domain metrics"
        corpus_titles = " | ".join(titles[:4])

        system_prompt = (
            "You are the JATAYU Research Opportunity Generator. Generate three deeply specific, actionable research proposals "
            "directly derived from the identified literature gaps and concrete corpus entities, tailored across three implementation levels: "
            "1. Beginner-friendly (focused empirical replication/comparison or sensitivity study, low resource overhead) "
            "2. Intermediate research (targeted methodological synthesis, experimental optimization, or cross-condition study) "
            "3. Advanced research (paradigm shift, mechanistic integration, or theoretical/architectural breakthrough).\n"
            "CRITICAL: Ground every title, architecture/protocol, dataset, tool, baseline, and metric strictly in the actual research topic and paper corpus—never output generic machine learning boilerplate unless the topic itself requires it.\n"
            "Include transparent multi-dimensional scoring between 0.0 and 1.0 for: gap_strength_score, novelty_score, "
            "feasibility_score, significance_score, and resource_compatibility_score."
        )

        user_prompt = f"""
        Research Topic: {topic}
        Research Question: {question or 'Not specified'}
        Corpus Titles: {corpus_titles}
        Corpus Methods: {corpus_methods}
        Corpus Datasets: {corpus_datasets}
        Corpus Metrics: {corpus_metrics}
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
        raw_opps = None
        if isinstance(result, dict):
            raw_opps = (
                result.get("opportunities")
                or result.get("items")
                or result.get("proposals")
                or result.get("research_opportunities")
            )
        elif isinstance(result, list):
            raw_opps = result
        if not isinstance(raw_opps, list) or not raw_opps:
            raw_opps = self.llm._extract_opportunities(user_prompt).get("opportunities", [])

        # Assign gap reference if available
        for i, opp in enumerate(raw_opps):
            if isinstance(opp, dict) and i < len(gaps) and isinstance(gaps[i], dict):
                opp["gap_id"] = gaps[i].get("id")
                opp["gap_title"] = gaps[i].get("title")

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "total_opportunities_generated": len(raw_opps),
            "opportunities": raw_opps
        }

