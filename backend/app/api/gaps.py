from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.models.analysis import ResearchGap, GapEvidence
from app.models.paper import Paper
from app.schemas.analysis import ResearchGapResponse, GapEvidenceResponse
from app.api.deps import get_current_user

router = APIRouter(prefix="/projects/{project_id}/gaps", tags=["Research Gap Intelligence"])

@router.get("", response_model=List[ResearchGapResponse])
async def get_project_gaps(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchGap).where(ResearchGap.project_id == project_id)
    res = await db.execute(stmt)
    gaps = res.scalars().all()

    output = []
    for g in gaps:
        ev_stmt = select(GapEvidence, Paper).join(Paper, GapEvidence.paper_id == Paper.id).where(GapEvidence.gap_id == g.id)
        ev_res = await db.execute(ev_stmt)
        evidence_items = []
        for ge, p in ev_res.all():
            evidence_items.append({
                "id": ge.id,
                "paper_id": ge.paper_id,
                "paper_title": p.title if p else None,
                "evidence_text": ge.evidence_text,
                "section_reference": ge.section_reference,
                "evidence_type": ge.evidence_type
            })

        output.append({
            "id": g.id,
            "title": g.title,
            "description": g.description,
            "category": g.category,
            "gap_nature": g.gap_nature,
            "supporting_paper_count": g.supporting_paper_count,
            "evidence_from_limitations": g.evidence_from_limitations,
            "evidence_from_methodology": g.evidence_from_methodology,
            "what_existing_attempted": g.what_existing_attempted,
            "what_remains_unexplored": g.what_remains_unexplored,
            "why_it_matters": g.why_it_matters,
            "research_impact": g.research_impact,
            "confidence_level": g.confidence_level,
            "evidence": evidence_items
        })

    return output

