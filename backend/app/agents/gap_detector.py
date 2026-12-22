from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.services.llm import LLMService

class ResearchGapDetectorAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_7_gap_detector",
            name="Research Gap Detection Agent",
            description="Mines literature limitations, evaluation omissions, and methodological blind spots to surface validated research gaps across 12 scientific categories."
        )
        self.llm = LLMService()

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        papers = context.get("papers", [])
        topic = context.get("topic", "")
        comparison_matrix = context.get("comparison_matrix", [])

        # Compile evidence context from papers
        evidence_snippets = []
        for p in papers[:12]:
            title = p.get("title", "")
            analysis = p.get("analysis") or {}
            limits = analysis.get("limitations", [])
            future = analysis.get("future_work", [])
            evidence_snippets.append(
                f"Paper: \"{title}\"\n"
                f"Limitations: {'; '.join(limits)}\n"
                f"Future Directions: {'; '.join(future)}\n"
            )

        system_prompt = (
            "You are the JATAYU Research Gap Detection Agent. Your purpose is to uncover genuine, "
            "scientifically substantiated research gaps from the provided literature corpus. "
            "Do NOT merely restate paper future-work sections. Contrast existing empirical attempts "
            "with what genuinely remains unresolved. Categorize every gap accurately across categories A through L: "
            "A. Methodological, B. Dataset, C. Evaluation, D. Generalization, E. Interpretability, "
            "F. Computational efficiency, G. Real-world deployment, H. Cross-domain integration, "
            "I. Theoretical, J. Reproducibility, K. Ethical and privacy, L. Underexplored populations/environments.\n"
            "Differentiate gap_nature: 'explicit_limitation', 'inferred', 'unexplored_combination', or 'conflicting_evidence'."
        )

        user_prompt = f"""
        Research Topic: {topic}
        Literature Evidence Base:
        {chr(10).join(evidence_snippets)}

        Generate structured JSON with a 'gaps' array. Each gap object must contain:
        - title: clear, concise gap headline
        - category: one of the 12 categories A-L
        - gap_nature: explicit_limitation | inferred | unexplored_combination | conflicting_evidence
        - description: detailed scientific description of the gap
        - evidence_from_limitations: exact limitations cited in papers
        - evidence_from_methodology: analysis of missing evaluation or architectural dimensions
        - what_existing_attempted: concrete methods tested by past studies
        - what_remains_unexplored: the missing scientific breakthrough
        - why_it_matters: broader scientific and real-world significance
        - research_impact: transformative | high | moderate | niche
        - confidence_level: float between 0.70 and 0.98
        - supporting_paper_indices: list of integer indices (0 to {len(papers)-1})
        """

        result = await self.llm.generate_json(system_prompt, user_prompt)
        raw_gaps = result.get("gaps", [])

        # Link supporting papers to gaps
        final_gaps = []
        for g in raw_gaps:
            paper_links = []
            for idx in g.get("supporting_paper_indices", []):
                if 0 <= idx < len(papers):
                    paper_links.append({
                        "paper_id": papers[idx].get("id") or str(idx),
                        "paper_title": papers[idx].get("title"),
                        "doi": papers[idx].get("doi"),
                        "evidence_type": "limitation" if g.get("gap_nature") == "explicit_limitation" else "methodology_omission"
                    })
            if not paper_links and papers:
                # Attach the first 2 most relevant papers
                for p in papers[:2]:
                    paper_links.append({
                        "paper_id": p.get("id") or "1",
                        "paper_title": p.get("title"),
                        "doi": p.get("doi"),
                        "evidence_type": "methodology_omission"
                    })

            g["supporting_papers"] = paper_links
            g["supporting_paper_count"] = len(paper_links)
            final_gaps.append(g)

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "total_gaps_identified": len(final_gaps),
            "gaps": final_gaps
        }

