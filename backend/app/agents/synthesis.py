from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.services.llm import LLMService

class CrossPaperSynthesisAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_6_synthesis",
            name="Cross-Paper Synthesis Agent",
            description="Performs multi-paper comparative synthesis, identifying methodology consensus, conflicting findings, and paradigm shifts."
        )
        self.llm = LLMService(task_role="gap_opportunity")

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        papers = context.get("papers", [])
        topic = context.get("topic", "")

        # Extract synthesis dimensions across papers
        methods_summary = []
        datasets_summary = []
        limitations_summary = []
        comparison_matrix = []

        def _unwrap_val(val: Any) -> str:
            if val is None:
                return ""
            if isinstance(val, dict):
                return str(val.get("value") or val.get("description") or val.get("text") or val.get("summary") or "")
            if isinstance(val, list):
                return ", ".join(_unwrap_val(x) for x in val if x is not None)
            return str(val)

        for p in papers:
            title = p.get("title", "")
            analysis = p.get("analysis") or {}
            method = _unwrap_val(analysis.get("research_methodology") or analysis.get("proposed_model")) or "Unspecified in available text"
            dataset = _unwrap_val(analysis.get("dataset")) or "Unspecified in available text"
            raw_metrics = analysis.get("evaluation_metrics") or ["Domain-specific metrics"]
            metrics = [_unwrap_val(m) for m in raw_metrics if m is not None] if isinstance(raw_metrics, list) else [_unwrap_val(raw_metrics)]
            raw_limits = analysis.get("limitations") or []
            limitations = [_unwrap_val(l) for l in raw_limits if l is not None] if isinstance(raw_limits, list) else [_unwrap_val(raw_limits)]

            methods_summary.append(method[:180])
            datasets_summary.append(dataset[:180])
            limitations_summary.extend(limitations[:2])

            comparison_matrix.append({
                "paper_title": title,
                "year": p.get("publication_year"),
                "venue": p.get("venue"),
                "methodology": method,
                "dataset": dataset,
                "metrics": metrics,
                "key_limitation": limitations[0] if limitations else "Explicit limitations not detailed in available excerpt."
            })

        system_prompt = (
            "You are the JATAYU Cross-Paper Synthesis Agent. Synthesize findings across the analyzed "
            "corpus. Highlight dominant methodologies, dataset standards, contradictory conclusions, "
            "and evolution of the field over time."
        )

        user_prompt = f"""
        Research Topic: {topic}
        Analyzed Papers Count: {len(papers)}
        Sample Methodologies: {', '.join(set(methods_summary[:8]))}
        Datasets: {', '.join(set(datasets_summary[:8]))}
        Repeated Limitations: {'; '.join(limitations_summary[:6])}

        Generate JSON synthesis with:
        - dominant_architectures: list of prevalent paradigms
        - common_datasets: list of benchmark datasets
        - evaluation_trends: summary of current metric standards
        - conflicting_findings: list of contradictions between studies
        - repeated_limitations: list of persistent challenges
        - domain_evolution: narrative of how the domain shifted over the publication window
        """

        synthesis_result = await self.llm.generate_json(system_prompt, user_prompt)

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "comparison_matrix": comparison_matrix,
            "synthesis": synthesis_result
        }

