from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.models.analysis import ResearchOpportunity, ResearchBlueprint
from app.schemas.analysis import ResearchOpportunityResponse, ResearchBlueprintResponse
from app.agents.novelty_validator import NoveltyValidationAgent
from app.api.deps import get_current_user

router = APIRouter(tags=["Research Opportunities & Blueprints"])
validator_agent = NoveltyValidationAgent()

@router.get("/projects/{project_id}/opportunities", response_model=List[ResearchOpportunityResponse])
async def list_opportunities(
    project_id: str,
    implementation_level: Optional[str] = None,  # beginner, intermediate, advanced
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchOpportunity).where(ResearchOpportunity.project_id == project_id)
    if implementation_level:
        stmt = stmt.where(ResearchOpportunity.implementation_level == implementation_level)

    res = await db.execute(stmt)
    opps = res.scalars().all()

    return [
        {
            "id": o.id,
            "gap_id": o.gap_id,
            "title": o.title,
            "research_problem": o.research_problem,
            "motivation": o.motivation,
            "novelty_hypothesis": o.novelty_hypothesis,
            "proposed_solution": o.proposed_solution,
            "suggested_methodology": o.suggested_methodology,
            "potential_model_architecture": o.potential_model_architecture,
            "suitable_datasets": o.suitable_datasets or [],
            "required_tools": o.required_tools or [],
            "experimental_design": o.experimental_design,
            "baselines_for_comparison": o.baselines_for_comparison or [],
            "evaluation_metrics": o.evaluation_metrics or [],
            "expected_contribution": o.expected_contribution,
            "implementation_level": o.implementation_level,
            "implementation_complexity": o.implementation_complexity,
            "estimated_timeline_months": o.estimated_timeline_months,
            "resource_requirements": o.resource_requirements,
            "potential_risks": o.potential_risks or [],
            "gap_strength_score": o.gap_strength_score,
            "novelty_score": o.novelty_score,
            "feasibility_score": o.feasibility_score,
            "significance_score": o.significance_score,
            "resource_compatibility_score": o.resource_compatibility_score,
            "overall_score": o.overall_score,
            "scoring_rationale": o.scoring_rationale,
            "novelty_status": o.novelty_status,
            "novelty_evidence": o.novelty_evidence,
            "prior_art_citations": o.prior_art_citations or [],
            "weak_hypothesis_warnings": o.weak_hypothesis_warnings or [],
            "is_saved": o.is_saved,
            "is_rejected": o.is_rejected
        }
        for o in opps
    ]

@router.post("/opportunities/{opportunity_id}/save")
async def toggle_save_opportunity(
    opportunity_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchOpportunity).where(ResearchOpportunity.id == opportunity_id)
    res = await db.execute(stmt)
    opp = res.scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    opp.is_saved = not opp.is_saved
    await db.commit()
    return {"status": "success", "is_saved": opp.is_saved}

@router.get("/projects/{project_id}/blueprints", response_model=List[ResearchBlueprintResponse])
async def list_blueprints(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchBlueprint).where(ResearchBlueprint.project_id == project_id)
    res = await db.execute(stmt)
    blueprints = res.scalars().all()

    return [
        {
            "id": b.id,
            "title": b.title,
            "abstract": b.abstract,
            "sections": b.sections or {},
            "mermaid_diagram": b.mermaid_diagram
        }
        for b in blueprints
    ]

