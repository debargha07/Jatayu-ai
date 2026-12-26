import asyncio
import json
import time
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.core.database import AsyncSessionLocal
from app.core.events import broadcaster
from app.models import (
    ResearchProject, ResearchScope, ResearchTask, AgentExecution,
    Paper, ProjectPaper, PaperAuthor, PaperKeyword, PaperAnalysis,
    PaperChunk, ResearchGap, GapEvidence, ResearchOpportunity,
    OpportunityEvidence, ResearchBlueprint, LiteratureReview,
    GeneratedReport, ActivityLog
)
from app.agents.planner import ResearchPlannerAgent
from app.agents.discovery import AcademicDiscoveryAgent
from app.agents.ranking import PaperRankingAgent
from app.agents.extractor import PaperRetrievalAgent
from app.agents.analyzer import IndividualPaperAnalyzerAgent
from app.agents.synthesis import CrossPaperSynthesisAgent
from app.agents.gap_detector import ResearchGapDetectorAgent
from app.agents.opportunity_gen import ResearchOpportunityGeneratorAgent
from app.agents.novelty_validator import NoveltyValidationAgent
from app.agents.report_agent import FinalReportAgent
import logging

logger = logging.getLogger(__name__)

# Registry of active running projects for pause/cancel controls
ACTIVE_PROJECT_SIGNALS: Dict[str, str] = {}  # project_id -> 'RUNNING' | 'PAUSED' | 'CANCELLED'

class MultiAgentOrchestrator:
    def __init__(self):
        self.planner = ResearchPlannerAgent()
        self.discovery = AcademicDiscoveryAgent()
        self.ranking = PaperRankingAgent()
        self.extractor = PaperRetrievalAgent()
        self.analyzer = IndividualPaperAnalyzerAgent()
        self.synthesis = CrossPaperSynthesisAgent()
        self.gap_detector = ResearchGapDetectorAgent()
        self.opportunity_gen = ResearchOpportunityGeneratorAgent()
        self.novelty_validator = NoveltyValidationAgent()
        self.report_agent = FinalReportAgent()

    async def run_pipeline(self, project_id: str):
        """Execute full 10-agent autonomous research pipeline with real-time SSE emissions."""
        ACTIVE_PROJECT_SIGNALS[project_id] = "RUNNING"
        context: Dict[str, Any] = {}

        stages = [
            ("research_planning", "Agent 1: Research Planner Agent", "Decomposing domain ontology & formulating multi-source queries", self.planner),
            ("academic_discovery", "Agent 2: Academic Discovery Agent", "Querying OpenAlex, arXiv, Crossref, Semantic Scholar, and PubMed", self.discovery),
            ("paper_ranking", "Agent 3: Paper Ranking and Collection Agent", "Deduplicating papers & ranking by relevance and citations", self.ranking),
            ("paper_extraction", "Agent 4: Paper Retrieval and Extraction Agent", "Downloading accessible open-access PDFs & extracting sections", self.extractor),
            ("paper_analysis", "Agent 5: Individual Paper Analysis Agent", "Decomposing collected literature across 17 scientific dimensions", self.analyzer),
            ("cross_paper_synthesis", "Agent 6: Cross-Paper Synthesis Agent", "Performing comparative analysis & mapping methodology matrix", self.synthesis),
            ("gap_detection", "Agent 7: Research Gap Detection Agent", "Detecting evidence-backed research gaps across 12 categories", self.gap_detector),
            ("opportunity_generation", "Agent 8: Research Opportunity Generator", "Generating beginner, intermediate, and advanced research proposals", self.opportunity_gen),
            ("novelty_validation", "Agent 9: Novelty Validation Agent", "Stress-testing hypotheses against prior art & verifying novelty", self.novelty_validator),
            ("final_report", "Agent 10: Final Research Report Agent", "Synthesizing comprehensive intelligence dossier & blueprint", self.report_agent),
        ]

        async with AsyncSessionLocal() as db:
            project_res = await db.execute(select(ResearchProject).where(ResearchProject.id == project_id))
            project = project_res.scalar_one_or_none()
            if not project:
                logger.error(f"Project {project_id} not found")
                return

            # Load project scope
            scope_res = await db.execute(select(ResearchScope).where(ResearchScope.project_id == project_id))
            scope = scope_res.scalar_one_or_none()

            context["topic"] = project.topic
            context["domain"] = project.domain
            context["research_question"] = project.research_question
            context["problem_statement"] = project.problem_statement
            context["keywords"] = project.keywords or []
            context["scope"] = {
                "year_start": scope.year_start if scope else 2019,
                "year_end": scope.year_end if scope else 2025,
                "preferred_sources": scope.preferred_sources if scope else ["OpenAlex", "arXiv", "Crossref"],
                "max_papers": scope.max_papers if scope else 25,
                "min_relevance_score": scope.min_relevance_score if scope else 0.5,
                "computational_resources": scope.computational_resources if scope else "single_gpu",
                "time_available_months": scope.time_available_months if scope else 6,
                "research_experience": scope.research_experience if scope else "intermediate"
            }

            project.status = "running"
            await db.commit()

        # Step through each stage
        total_stages = len(stages)
        for stage_idx, (stage_key, agent_name, description, agent_instance) in enumerate(stages):
            # Check pause / cancel signals
            signal = ACTIVE_PROJECT_SIGNALS.get(project_id, "RUNNING")
            while signal == "PAUSED":
                await asyncio.sleep(1)
                signal = ACTIVE_PROJECT_SIGNALS.get(project_id, "RUNNING")

            if signal == "CANCELLED":
                await self._update_project_status(project_id, "cancelled", stage_key)
                await broadcaster.broadcast(project_id, {
                    "type": "PIPELINE_CANCELLED",
                    "stage": stage_key,
                    "message": "Research pipeline execution cancelled by user."
                })
                return

            # Broadcast stage start
            current_progress = round((stage_idx / total_stages) * 100, 1)
            await self._update_project_stage(project_id, stage_key, current_progress)
            await broadcaster.broadcast(project_id, {
                "type": "STAGE_STARTED",
                "stage": stage_key,
                "agent_name": agent_name,
                "description": description,
                "stage_index": stage_idx,
                "total_stages": total_stages,
                "progress_percentage": current_progress
            })

            start_time = time.time()
            try:
                # Execute agent
                result = await agent_instance.execute(project_id, context)
                exec_time_ms = int((time.time() - start_time) * 1000)

                # Persist intermediate results and update context
                await self._persist_stage_results(project_id, stage_key, result, context)

                # Broadcast stage completion
                await broadcaster.broadcast(project_id, {
                    "type": "STAGE_COMPLETED",
                    "stage": stage_key,
                    "agent_name": agent_name,
                    "execution_time_ms": exec_time_ms,
                    "papers_found": context.get("papers_count", 0),
                    "papers_analyzed": context.get("papers_analyzed_count", 0),
                    "gaps_found": len(context.get("gaps", [])),
                    "opportunities_found": len(context.get("opportunities", []))
                })

            except Exception as e:
                logger.error(f"Error in stage {stage_key}: {e}", exc_info=True)
                await broadcaster.broadcast(project_id, {
                    "type": "STAGE_ERROR",
                    "stage": stage_key,
                    "agent_name": agent_name,
                    "error": str(e)
                })
                await self._update_project_status(project_id, "failed", stage_key)
                return

        # Complete pipeline
        await self._update_project_status(project_id, "completed", "completed", 100.0)
        ACTIVE_PROJECT_SIGNALS[project_id] = "COMPLETED"
        await broadcaster.broadcast(project_id, {
            "type": "PIPELINE_COMPLETED",
            "message": "All 10 autonomous research agents concluded successfully.",
            "progress_percentage": 100.0
        })

    async def _update_project_stage(self, project_id: str, stage_key: str, progress: float):
        async with AsyncSessionLocal() as db:
            await db.execute(
                update(ResearchProject)
                .where(ResearchProject.id == project_id)
                .values(current_stage=stage_key, progress_percentage=progress)
            )
            await db.commit()

    async def _update_project_status(self, project_id: str, status: str, stage_key: str, progress: Optional[float] = None):
        async with AsyncSessionLocal() as db:
            values: Dict[str, Any] = {"status": status, "current_stage": stage_key}
            if progress is not None:
                values["progress_percentage"] = progress
            await db.execute(
                update(ResearchProject)
                .where(ResearchProject.id == project_id)
                .values(**values)
            )
            await db.commit()

    async def _persist_stage_results(self, project_id: str, stage_key: str, result: Dict[str, Any], context: Dict[str, Any]):
        """Persist intermediate agent outputs into database models and propagate context."""
        async with AsyncSessionLocal() as db:
            if stage_key == "research_planning":
                plan = result.get("plan", {})
                context["search_queries"] = plan.get("search_queries", [])

            elif stage_key == "academic_discovery":
                context["raw_papers"] = result.get("papers", [])

            elif stage_key == "paper_ranking":
                ranked_papers = result.get("papers", [])
                context["papers"] = ranked_papers
                context["papers_count"] = len(ranked_papers)

                # Batch-load existing canonical papers by DOI and existing ProjectPaper links
                candidate_dois = [p.get("doi") for p in ranked_papers if p.get("doi")]
                existing_by_doi: Dict[str, Paper] = {}
                if candidate_dois:
                    doi_res = await db.execute(select(Paper).where(Paper.doi.in_(candidate_dois)))
                    for existing_p in doi_res.scalars().all():
                        if existing_p.doi:
                            existing_by_doi[existing_p.doi] = existing_p

                pp_res = await db.execute(
                    select(ProjectPaper.paper_id).where(ProjectPaper.project_id == project_id)
                )
                existing_pp_ids = set(pp_res.scalars().all())

                new_objects = []
                for p_dict in ranked_papers:
                    doi = p_dict.get("doi")
                    paper = existing_by_doi.get(doi) if doi else None

                    if not paper:
                        paper_id = str(uuid.uuid4())
                        paper = Paper(
                            id=paper_id,
                            doi=doi,
                            title=p_dict.get("title") or "Untitled",
                            abstract=p_dict.get("abstract"),
                            publication_year=p_dict.get("publication_year"),
                            publication_date=p_dict.get("publication_date"),
                            venue=p_dict.get("venue"),
                            citation_count=p_dict.get("citation_count") or 0,
                            primary_source=p_dict.get("primary_source", "OpenAlex"),
                            landing_page_url=p_dict.get("landing_page_url"),
                            pdf_url=p_dict.get("pdf_url"),
                            is_open_access=p_dict.get("is_open_access", False),
                            open_access_status=p_dict.get("open_access_status", "unknown"),
                            is_review_paper=p_dict.get("is_review_paper", False)
                        )
                        new_objects.append(paper)
                        if doi:
                            existing_by_doi[doi] = paper

                        for a in p_dict.get("authors") or []:
                            new_objects.append(PaperAuthor(
                                paper_id=paper_id,
                                name=a.get("name", "Unknown"),
                                affiliation=a.get("affiliation"),
                                orcid=a.get("orcid")
                            ))

                        for kw in p_dict.get("keywords") or []:
                            new_objects.append(PaperKeyword(
                                paper_id=paper_id,
                                keyword=kw
                            ))

                    p_dict["id"] = paper.id

                    if paper.id not in existing_pp_ids:
                        existing_pp_ids.add(paper.id)
                        new_objects.append(ProjectPaper(
                            project_id=project_id,
                            paper_id=paper.id,
                            relevance_score=p_dict.get("relevance_score", 0.7),
                            relevance_rationale=p_dict.get("relevance_rationale"),
                            is_foundational=p_dict.get("is_foundational", False)
                        ))

                if new_objects:
                    db.add_all(new_objects)

                await db.execute(
                    update(ResearchProject)
                    .where(ResearchProject.id == project_id)
                    .values(total_papers_found=len(ranked_papers))
                )
                await db.commit()

            elif stage_key == "paper_extraction":
                # Updated papers with full-text or abstract chunks
                context["papers"] = result.get("papers", [])

            elif stage_key == "paper_analysis":
                analyzed_papers = result.get("papers", [])
                context["papers"] = analyzed_papers
                context["papers_analyzed_count"] = len(analyzed_papers)

                def _unwrap_item(val: Any) -> str:
                    if val is None:
                        return ""
                    if isinstance(val, dict):
                        main = val.get("value") or val.get("description") or val.get("text") or val.get("summary") or val.get("finding") or ""
                        ev = val.get("evidence") or val.get("citation") or ""
                        if main and ev and str(ev).strip().lower() not in {"none", "n/a", ""}:
                            return f"{main} ({ev})"
                        if main:
                            return str(main)
                        return "; ".join(f"{k}: {v}" for k, v in val.items() if v is not None)
                    return str(val)

                def _as_text(val: Any, default: Any = None) -> Any:
                    if val is None:
                        return default
                    if isinstance(val, str):
                        return val
                    if isinstance(val, list):
                        parts = [_unwrap_item(x) for x in val if x is not None]
                        return "; ".join(p for p in parts if p) or default
                    if isinstance(val, dict):
                        unwrapped = _unwrap_item(val)
                        return unwrapped or default
                    return str(val)

                def _as_list(val: Any) -> list:
                    if val is None:
                        return []
                    if isinstance(val, list):
                        out = []
                        for x in val:
                            s = _unwrap_item(x).strip()
                            if s:
                                out.append(s)
                        return out
                    if isinstance(val, dict):
                        s = _unwrap_item(val).strip()
                        return [s] if s else []
                    s = str(val).strip()
                    return [s] if s else []

                for p_dict in analyzed_papers:
                    p_id = p_dict.get("id")
                    analysis_data = p_dict.get("analysis", {})
                    if p_id and analysis_data:
                        # Check existing
                        pa_res = await db.execute(select(PaperAnalysis).where(PaperAnalysis.paper_id == p_id))
                        pa = pa_res.scalar_one_or_none()
                        if not pa:
                            perf = analysis_data.get("performance_results")
                            ev_cit = analysis_data.get("evidence_citations")
                            try:
                                conf = float(analysis_data.get("confidence_score") or 0.75)
                            except (TypeError, ValueError):
                                conf = 0.75
                            pa = PaperAnalysis(
                                paper_id=p_id,
                                analysis_scope=_as_text(analysis_data.get("analysis_scope"), "abstract_only"),
                                research_problem=_as_text(analysis_data.get("research_problem")),
                                research_objectives=_as_text(analysis_data.get("research_objectives")),
                                research_motivation=_as_text(analysis_data.get("research_motivation")),
                                research_hypothesis=_as_text(analysis_data.get("research_hypothesis")),
                                research_methodology=_as_text(analysis_data.get("research_methodology")),
                                proposed_model=_as_text(analysis_data.get("proposed_model")),
                                dataset=_as_text(analysis_data.get("dataset")),
                                sample_size=_as_text(analysis_data.get("sample_size")),
                                experimental_setup=_as_text(analysis_data.get("experimental_setup")),
                                evaluation_metrics=_as_list(analysis_data.get("evaluation_metrics")),
                                major_findings=_as_list(analysis_data.get("major_findings")),
                                performance_results=perf if isinstance(perf, dict) else ({"summary": str(perf)} if perf else {}),
                                limitations=_as_list(analysis_data.get("limitations")),
                                future_work=_as_list(analysis_data.get("future_work")),
                                claimed_contributions=_as_list(analysis_data.get("claimed_contributions")),
                                research_assumptions=_as_list(analysis_data.get("research_assumptions")),
                                reproducibility_info=_as_text(analysis_data.get("reproducibility_info")),
                                evidence_citations=ev_cit if isinstance(ev_cit, dict) else ({"note": str(ev_cit)} if ev_cit else {}),
                                confidence_score=conf
                            )
                            db.add(pa)

                await db.execute(
                    update(ResearchProject)
                    .where(ResearchProject.id == project_id)
                    .values(total_papers_analyzed=len(analyzed_papers))
                )
                await db.commit()

            elif stage_key == "cross_paper_synthesis":
                context["comparison_matrix"] = result.get("comparison_matrix", [])
                context["synthesis"] = result.get("synthesis", {})

                # Save LiteratureReview record
                raw_limits = context["synthesis"].get("repeated_limitations", [])
                evo_str = "\n- ".join(str(x) for x in raw_limits) if isinstance(raw_limits, list) else str(raw_limits or "")
                dom_evo = context["synthesis"].get("domain_evolution", "")
                if isinstance(dom_evo, list):
                    dom_evo = " ".join(str(x) for x in dom_evo)
                lit_rev = LiteratureReview(
                    project_id=project_id,
                    title=f"Synthesized Literature Review: {context.get('topic')}",
                    thematic_groups=context["synthesis"].get("dominant_architectures", []) or [],
                    methodology_comparison_table=result.get("comparison_matrix", []) or [],
                    critical_synthesis=str(dom_evo or ""),
                    research_evolution=evo_str,
                    contradictory_findings=context["synthesis"].get("conflicting_findings", []) or []
                )
                db.add(lit_rev)
                await db.commit()

            elif stage_key == "gap_detection":
                gaps = result.get("gaps", [])
                context["gaps"] = gaps

                for g_dict in gaps:
                    gap = ResearchGap(
                        project_id=project_id,
                        title=g_dict.get("title", "Research Gap"),
                        description=g_dict.get("description", ""),
                        category=g_dict.get("category", "A. Methodological gaps"),
                        gap_nature=g_dict.get("gap_nature", "inferred"),
                        supporting_paper_count=g_dict.get("supporting_paper_count", 0),
                        evidence_from_limitations=g_dict.get("evidence_from_limitations"),
                        evidence_from_methodology=g_dict.get("evidence_from_methodology"),
                        what_existing_attempted=g_dict.get("what_existing_attempted"),
                        what_remains_unexplored=g_dict.get("what_remains_unexplored"),
                        why_it_matters=g_dict.get("why_it_matters"),
                        research_impact=g_dict.get("research_impact", "high"),
                        confidence_level=g_dict.get("confidence_level", 0.85)
                    )
                    db.add(gap)
                    await db.flush()
                    g_dict["id"] = gap.id

                    for sp in g_dict.get("supporting_papers", []):
                        p_id = sp.get("paper_id")
                        if p_id and len(str(p_id)) == 36:  # Valid UUID
                            ge = GapEvidence(
                                gap_id=gap.id,
                                paper_id=p_id,
                                evidence_text=sp.get("evidence_type", "limitation"),
                                evidence_type=sp.get("evidence_type", "limitation")
                            )
                            db.add(ge)

                await db.execute(
                    update(ResearchProject)
                    .where(ResearchProject.id == project_id)
                    .values(total_gaps_found=len(gaps))
                )
                await db.commit()

            elif stage_key == "opportunity_generation":
                context["opportunities"] = result.get("opportunities", [])

            elif stage_key == "novelty_validation":
                validated_opps = result.get("opportunities", [])
                context["opportunities"] = validated_opps

                def _opp_list(val: Any) -> list:
                    if val is None:
                        return []
                    if isinstance(val, list):
                        return [str(x) for x in val if x is not None]
                    return [str(val)]

                def _opp_text(val: Any, default: str = "") -> str:
                    if val is None:
                        return default
                    if isinstance(val, list):
                        return "; ".join(str(x) for x in val if x is not None)
                    if isinstance(val, dict):
                        return json.dumps(val, ensure_ascii=False)
                    return str(val)

                def _opp_float(val: Any, default: float) -> float:
                    try:
                        return float(val) if val is not None else default
                    except (TypeError, ValueError):
                        return default

                def _opp_int(val: Any, default: int) -> int:
                    try:
                        return int(val) if val is not None else default
                    except (TypeError, ValueError):
                        return default

                for opp_dict in validated_opps:
                    if not isinstance(opp_dict, dict):
                        continue
                    opp = ResearchOpportunity(
                        project_id=project_id,
                        gap_id=opp_dict.get("gap_id"),
                        title=_opp_text(opp_dict.get("title"), "Research Opportunity"),
                        research_problem=_opp_text(opp_dict.get("research_problem")),
                        motivation=_opp_text(opp_dict.get("motivation")),
                        novelty_hypothesis=_opp_text(opp_dict.get("novelty_hypothesis")),
                        proposed_solution=_opp_text(opp_dict.get("proposed_solution")),
                        suggested_methodology=_opp_text(opp_dict.get("suggested_methodology")),
                        potential_model_architecture=_opp_text(opp_dict.get("potential_model_architecture")) or None,
                        suitable_datasets=_opp_list(opp_dict.get("suitable_datasets")),
                        required_tools=_opp_list(opp_dict.get("required_tools")),
                        experimental_design=_opp_text(opp_dict.get("experimental_design")) or None,
                        baselines_for_comparison=_opp_list(opp_dict.get("baselines_for_comparison")),
                        evaluation_metrics=_opp_list(opp_dict.get("evaluation_metrics")),
                        expected_contribution=_opp_text(opp_dict.get("expected_contribution")) or None,
                        implementation_level=_opp_text(opp_dict.get("implementation_level"), "intermediate"),
                        implementation_complexity=_opp_text(opp_dict.get("implementation_complexity"), "moderate"),
                        estimated_timeline_months=_opp_int(opp_dict.get("estimated_timeline_months"), 6),
                        resource_requirements=_opp_text(opp_dict.get("resource_requirements")) or None,
                        potential_risks=_opp_list(opp_dict.get("potential_risks")),
                        gap_strength_score=_opp_float(opp_dict.get("gap_strength_score"), 0.8),
                        novelty_score=_opp_float(opp_dict.get("novelty_score"), 0.8),
                        feasibility_score=_opp_float(opp_dict.get("feasibility_score"), 0.8),
                        significance_score=_opp_float(opp_dict.get("significance_score"), 0.85),
                        resource_compatibility_score=_opp_float(opp_dict.get("resource_compatibility_score"), 0.8),
                        overall_score=_opp_float(opp_dict.get("overall_score"), 0.82),
                        scoring_rationale=_opp_text(opp_dict.get("scoring_rationale")) or None,
                        novelty_status=_opp_text(opp_dict.get("novelty_status"), "strongly_differentiated"),
                        novelty_evidence=_opp_text(opp_dict.get("novelty_evidence")) or None,
                        prior_art_citations=_opp_list(opp_dict.get("prior_art_citations")),
                        weak_hypothesis_warnings=_opp_list(opp_dict.get("weak_hypothesis_warnings"))
                    )
                    db.add(opp)
                    await db.flush()
                    opp_dict["id"] = opp.id

                    def _safe_node(label: Optional[str], fallback: str) -> str:
                        cleaned = "".join(ch if ch.isalnum() or ch in " -_+/:." else " " for ch in (label or fallback))
                        cleaned = " ".join(cleaned.split())[:52]
                        return cleaned or fallback

                    ds_list = opp.suitable_datasets or []
                    base_list = opp.baselines_for_comparison or []
                    met_list = opp.evaluation_metrics or []
                    tools_list = opp.required_tools or []
                    risks_list = opp.potential_risks or []

                    ds_label = _safe_node(", ".join(ds_list[:2]), f"{context.get('topic', 'Domain')} Corpus")
                    meth_label = _safe_node(opp.suggested_methodology, "Proposed Methodology")
                    arch_label = _safe_node(opp.potential_model_architecture, (opp.title or "Research Design")[:48])
                    base_label = _safe_node(", ".join(base_list[:2]), "Literature Baselines")
                    metr_label = _safe_node(", ".join(met_list[:2]), "Primary Evaluation Metrics")

                    blueprint = ResearchBlueprint(
                        project_id=project_id,
                        opportunity_id=opp.id,
                        title=f"Research Proposal Blueprint: {opp.title}",
                        abstract=opp.novelty_hypothesis,
                        sections={
                            "problem_statement": opp.research_problem,
                            "motivation": opp.motivation,
                            "novelty_hypothesis": opp.novelty_hypothesis,
                            "proposed_solution": opp.proposed_solution,
                            "suggested_methodology": opp.suggested_methodology,
                            "architecture": opp.potential_model_architecture or "",
                            "datasets": ", ".join(ds_list),
                            "baselines": ", ".join(base_list),
                            "evaluation_metrics": ", ".join(met_list),
                            "required_tools": ", ".join(tools_list),
                            "experimental_design": opp.experimental_design or "",
                            "timeline_and_resources": f"{opp.estimated_timeline_months or 6} months | {opp.resource_requirements or 'Configured workspace compute'}",
                            "potential_risks": "; ".join(risks_list),
                            "expected_contributions": opp.expected_contribution or ""
                        },
                        mermaid_diagram=(
                            "flowchart TD\n"
                            f'  A["{ds_label}"] --> B["{meth_label}"]\n'
                            f'  B --> C["{arch_label}"]\n'
                            f'  C --> D["Compare vs: {base_label}"]\n'
                            f'  D --> E["Evaluate: {metr_label}"]'
                        )
                    )
                    db.add(blueprint)

                await db.execute(
                    update(ResearchProject)
                    .where(ResearchProject.id == project_id)
                    .values(total_opportunities_found=len(validated_opps))
                )
                await db.commit()

            elif stage_key == "final_report":
                report_info = result.get("report", {})
                report = GeneratedReport(
                    project_id=project_id,
                    title=report_info.get("title", "JATAYU Research Dossier"),
                    report_type="full_intelligence",
                    format="markdown",
                    file_path=report_info.get("pdf_path"),
                    content_markdown=report_info.get("content_markdown")
                )
                db.add(report)
                await db.commit()

orchestrator = MultiAgentOrchestrator()

