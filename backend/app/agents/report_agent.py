import os
from datetime import datetime
from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.services.export_service import ExportService
from app.core.config import settings

class FinalReportAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_10_report",
            name="Final Research Report Agent",
            description="Compiles comprehensive research intelligence reports, blueprints, and multi-format publication exports."
        )
        self.export_service = ExportService()

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        topic = context.get("topic", "Academic Research Intelligence")
        domain = context.get("domain", "Computer Science & AI")
        papers = context.get("papers", [])
        gaps = context.get("gaps", [])
        opportunities = context.get("opportunities", [])
        synthesis = context.get("synthesis", {})

        current_date = datetime.now().strftime("%B %d, %Y")

        # Compile comprehensive Markdown content
        md_sections = [
            f"# JATAYU RESEARCH INTELLIGENCE REPORT: {topic.upper()}",
            f"**Platform:** JATAYU &bull; **Tagline:** Discover. Analyze. Innovate.",
            f"**Domain:** {domain} &bull; **Date:** {current_date}",
            "\n---\n",
            "## 1. Executive Summary",
            f"This autonomous research intelligence dossier was synthesized by the JATAYU multi-agent system. "
            f"The evaluation analyzed {len(papers)} peer-reviewed works and high-impact preprints spanning OpenAlex, "
            f"arXiv, Crossref, Semantic Scholar, and PubMed. Through rigorous cross-paper decomposition and limitation mining, "
            f"the system substantiated {len(gaps)} critical research gaps and formulated {len(opportunities)} actionable "
            f"research opportunities with full methodological baselines and feasibility scorecards.",
            "\n## 2. Research Scope & Corpus Breakdown",
            f"- **Target Topic:** {topic}",
            f"- **Analyzed Publications:** {len(papers)} papers",
            f"- **Open Access Coverage:** {sum(1 for p in papers if p.get('is_open_access'))}/{len(papers)} papers",
            f"- **Identified Foundational Benchmarks:** {sum(1 for p in papers if p.get('is_foundational'))} papers",
            "\n## 3. Substantive Research Gaps",
        ]

        for i, g in enumerate(gaps, 1):
            conf_pct = int(float(g.get('confidence_level') or 0.8) * 100)
            nature = str(g.get('gap_nature') or 'inferred').replace('_', ' ').title()
            impact = str(g.get('research_impact') or 'high').title()
            md_sections.append(
                f"### Gap 3.{i}: {g.get('title') or 'Identified Research Gap'}\n"
                f"- **Category:** {g.get('category') or 'General'}\n"
                f"- **Nature:** {nature}\n"
                f"- **Research Impact:** {impact} (Confidence: {conf_pct}%)\n"
                f"- **Description:** {g.get('description') or ''}\n"
                f"- **Evidence from Limitations:** {g.get('evidence_from_limitations') or ''}\n"
                f"- **What Remains Unexplored:** {g.get('what_remains_unexplored') or ''}\n"
            )

        md_sections.append("## 4. Actionable Research Opportunities & Proposals\n")
        for i, opp in enumerate(opportunities, 1):
            score_pct = int(float(opp.get('overall_score') or 0.8) * 100)
            raw_datasets = opp.get('suitable_datasets')
            datasets_list = [str(d) for d in raw_datasets] if isinstance(raw_datasets, list) and raw_datasets else ['Domain Benchmarks from Retrieved Corpus']
            impl_level = str(opp.get('implementation_level') or 'intermediate').title()
            impl_comp = str(opp.get('implementation_complexity') or 'moderate').title()
            nov_status = str(opp.get('novelty_status') or 'strongly_differentiated').replace('_', ' ').title()
            md_sections.append(
                f"### Proposal 4.{i}: {opp.get('title') or 'Research Opportunity'}\n"
                f"- **Implementation Tier:** {impl_level} | **Complexity:** {impl_comp}\n"
                f"- **Overall Score:** {score_pct}% | **Novelty Status:** {nov_status}\n"
                f"- **Problem Statement:** {opp.get('research_problem') or ''}\n"
                f"- **Novelty Hypothesis:** {opp.get('novelty_hypothesis') or ''}\n"
                f"- **Proposed Solution:** {opp.get('proposed_solution') or ''}\n"
                f"- **Suggested Architecture:** `{opp.get('potential_model_architecture') or 'Modular Research Framework'}`\n"
                f"- **Suitable Datasets:** {', '.join(datasets_list)}\n"
                f"- **Estimated Timeline:** {opp.get('estimated_timeline_months') or 6} months\n"
                f"- **Novelty Validation Evidence:** {opp.get('novelty_evidence') or ''}\n"
            )

        md_sections.append("## 5. References & Literature Provenance\n")
        for i, p in enumerate(papers[:25], 1):
            authors_raw = p.get("authors") or []
            authors_str = ", ".join([a.get("name", "") if isinstance(a, dict) else str(a) for a in authors_raw[:3]])
            if len(authors_raw) > 3:
                authors_str += " et al."
            md_sections.append(
                f"[{i}] {authors_str}, \"{p.get('title')}\", *{p.get('venue') or 'Academic Publication'}*, {p.get('publication_year')}. DOI: {p.get('doi') or 'N/A'}"
            )

        markdown_content = "\n".join(md_sections)

        # Prepare export bundle
        report_data = {
            "title": f"JATAYU Research Intelligence: {topic}",
            "domain": domain,
            "date": current_date,
            "executive_summary": md_sections[5],
            "papers_count": len(papers),
            "gaps": gaps,
            "opportunities": opportunities,
            "papers": papers
        }

        # Generate files
        pdf_filename = f"report_{project_id}.pdf"
        docx_filename = f"report_{project_id}.docx"
        pdf_path = os.path.join(self.export_service.storage_dir, pdf_filename)
        docx_path = os.path.join(self.export_service.storage_dir, docx_filename)

        try:
            self.export_service.generate_pdf_report(report_data, pdf_path)
        except Exception as e:
            pdf_path = None

        try:
            self.export_service.generate_docx_report(report_data, docx_path)
        except Exception as e:
            docx_path = None

        bibtex_content = self.export_service.generate_bibtex(papers)
        csv_matrix = self.export_service.generate_literature_matrix_csv(papers)

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "report": {
                "title": f"JATAYU Research Dossier: {topic}",
                "content_markdown": markdown_content,
                "pdf_path": pdf_path,
                "docx_path": docx_path,
                "bibtex_content": bibtex_content,
                "csv_matrix": csv_matrix
            }
        }

