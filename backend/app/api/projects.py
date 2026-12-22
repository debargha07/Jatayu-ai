from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.core.database import get_db
from app.models.user import User
from app.models.project import ResearchProject, ResearchScope
from app.models.paper import ProjectPaper, Paper, PaperAnalysis
from app.models.analysis import ResearchGap, ResearchOpportunity
from app.models.report import ActivityLog
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.api.deps import get_current_user

router = APIRouter(tags=["Research Projects"])

@router.get("/projects", response_model=List[ProjectResponse])
async def list_projects(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(ResearchProject)
        .where(ResearchProject.user_id == user.id)
        .order_by(desc(ResearchProject.created_at))
    )
    res = await db.execute(stmt)
    projects = res.scalars().all()

    output = []
    for p in projects:
        # Load scope
        scope_res = await db.execute(select(ResearchScope).where(ResearchScope.project_id == p.id))
        scope = scope_res.scalar_one_or_none()

        output.append({
            "id": p.id,
            "user_id": p.user_id,
            "title": p.title,
            "domain": p.domain,
            "topic": p.topic,
            "research_question": p.research_question,
            "problem_statement": p.problem_statement,
            "keywords": p.keywords or [],
            "objective": p.objective,
            "status": p.status,
            "progress_percentage": p.progress_percentage,
            "current_stage": p.current_stage,
            "total_papers_found": p.total_papers_found,
            "total_papers_analyzed": p.total_papers_analyzed,
            "total_gaps_found": p.total_gaps_found,
            "total_opportunities_found": p.total_opportunities_found,
            "created_at": p.created_at.isoformat() if p.created_at else None,
            "updated_at": p.updated_at.isoformat() if p.updated_at else None,
            "scope": {
                "year_start": scope.year_start if scope else 2019,
                "year_end": scope.year_end if scope else 2025,
                "preferred_sources": scope.preferred_sources if scope else ["OpenAlex", "arXiv", "Crossref"],
                "max_papers": scope.max_papers if scope else 30,
                "computational_resources": scope.computational_resources if scope else "single_gpu",
                "time_available_months": scope.time_available_months if scope else 6
            } if scope else None
        })

    return output

@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    req: ProjectCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    project = ResearchProject(
        user_id=user.id,
        title=req.title,
        domain=req.domain,
        topic=req.topic,
        research_question=req.research_question,
        problem_statement=req.problem_statement,
        keywords=req.keywords or [],
        objective=req.objective or "find_research_gaps",
        status="draft",
        progress_percentage=0.0,
        current_stage="idle"
    )
    db.add(project)
    await db.flush()

    scope_data = req.scope
    scope = ResearchScope(
        project_id=project.id,
        year_start=scope_data.year_start if scope_data else 2019,
        year_end=scope_data.year_end if scope_data else 2025,
        min_relevance_score=scope_data.min_relevance_score if scope_data else 0.6,
        preferred_sources=scope_data.preferred_sources if scope_data else ["OpenAlex", "arXiv", "Crossref"],
        include_reviews=scope_data.include_reviews if scope_data else True,
        include_conferences=scope_data.include_conferences if scope_data else True,
        include_preprints=scope_data.include_preprints if scope_data else True,
        prefer_open_access=scope_data.prefer_open_access if scope_data else True,
        max_papers=scope_data.max_papers if scope_data else 30,
        language=scope_data.language if scope_data else "en",
        computational_resources=scope_data.computational_resources if scope_data else "single_gpu",
        available_datasets=scope_data.available_datasets if scope_data else None,
        preferred_languages=scope_data.preferred_languages if scope_data else ["Python", "PyTorch"],
        hardware_specs=scope_data.hardware_specs if scope_data else None,
        time_available_months=scope_data.time_available_months if scope_data else 6,
        research_experience=scope_data.research_experience if scope_data else "intermediate"
    )
    db.add(scope)

    # Log activity
    log = ActivityLog(
        user_id=user.id,
        project_id=project.id,
        action_type="project_created",
        description=f"Initialized research project: \"{project.title}\""
    )
    db.add(log)
    await db.commit()

    return {
        "id": project.id,
        "user_id": project.user_id,
        "title": project.title,
        "domain": project.domain,
        "topic": project.topic,
        "research_question": project.research_question,
        "problem_statement": project.problem_statement,
        "keywords": project.keywords,
        "objective": project.objective,
        "status": project.status,
        "progress_percentage": project.progress_percentage,
        "current_stage": project.current_stage,
        "total_papers_found": 0,
        "total_papers_analyzed": 0,
        "total_gaps_found": 0,
        "total_opportunities_found": 0,
        "created_at": project.created_at.isoformat() if project.created_at else None,
        "updated_at": project.updated_at.isoformat() if project.updated_at else None,
        "scope": {
            "year_start": scope.year_start,
            "year_end": scope.year_end,
            "preferred_sources": scope.preferred_sources,
            "max_papers": scope.max_papers,
            "computational_resources": scope.computational_resources,
            "time_available_months": scope.time_available_months
        }
    }

@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchProject).where(ResearchProject.id == project_id, ResearchProject.user_id == user.id)
    res = await db.execute(stmt)
    project = res.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Research project not found")

    scope_res = await db.execute(select(ResearchScope).where(ResearchScope.project_id == project.id))
    scope = scope_res.scalar_one_or_none()

    return {
        "id": project.id,
        "user_id": project.user_id,
        "title": project.title,
        "domain": project.domain,
        "topic": project.topic,
        "research_question": project.research_question,
        "problem_statement": project.problem_statement,
        "keywords": project.keywords or [],
        "objective": project.objective,
        "status": project.status,
        "progress_percentage": project.progress_percentage,
        "current_stage": project.current_stage,
        "total_papers_found": project.total_papers_found,
        "total_papers_analyzed": project.total_papers_analyzed,
        "total_gaps_found": project.total_gaps_found,
        "total_opportunities_found": project.total_opportunities_found,
        "created_at": project.created_at.isoformat() if project.created_at else None,
        "updated_at": project.updated_at.isoformat() if project.updated_at else None,
        "scope": {
            "year_start": scope.year_start if scope else 2019,
            "year_end": scope.year_end if scope else 2025,
            "preferred_sources": scope.preferred_sources if scope else ["OpenAlex", "arXiv", "Crossref"],
            "max_papers": scope.max_papers if scope else 30,
            "computational_resources": scope.computational_resources if scope else "single_gpu",
            "time_available_months": scope.time_available_months if scope else 6
        } if scope else None
    }

@router.patch("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    req: ProjectUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchProject).where(ResearchProject.id == project_id, ResearchProject.user_id == user.id)
    res = await db.execute(stmt)
    project = res.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if req.title is not None:
        project.title = req.title
    if req.domain is not None:
        project.domain = req.domain
    if req.topic is not None:
        project.topic = req.topic
    if req.research_question is not None:
        project.research_question = req.research_question
    if req.problem_statement is not None:
        project.problem_statement = req.problem_statement
    if req.keywords is not None:
        project.keywords = req.keywords
    if req.objective is not None:
        project.objective = req.objective
    if req.status is not None:
        project.status = req.status

    await db.commit()
    return await get_project(project_id, user, db)

@router.delete("/projects/{project_id}")
async def delete_project(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchProject).where(ResearchProject.id == project_id, ResearchProject.user_id == user.id)
    res = await db.execute(stmt)
    project = res.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    await db.delete(project)
    await db.commit()
    return {"status": "success", "message": "Project removed successfully"}

@router.get("/dashboard/stats")
async def get_dashboard_stats(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Real dynamic statistics fetched directly from database tables."""
    # Active projects count
    p_stmt = select(func.count(ResearchProject.id)).where(ResearchProject.user_id == user.id)
    p_count = (await db.execute(p_stmt)).scalar() or 0

    # Total papers across projects
    papers_stmt = (
        select(func.count(ProjectPaper.id))
        .join(ResearchProject, ProjectPaper.project_id == ResearchProject.id)
        .where(ResearchProject.user_id == user.id)
    )
    papers_collected = (await db.execute(papers_stmt)).scalar() or 0

    # Total papers analyzed
    analyzed_stmt = (
        select(func.count(PaperAnalysis.id))
        .join(Paper, PaperAnalysis.paper_id == Paper.id)
        .join(ProjectPaper, ProjectPaper.paper_id == Paper.id)
        .join(ResearchProject, ProjectPaper.project_id == ResearchProject.id)
        .where(ResearchProject.user_id == user.id)
    )
    papers_analyzed = (await db.execute(analyzed_stmt)).scalar() or 0

    # Total research opportunities discovered
    opp_stmt = (
        select(func.count(ResearchOpportunity.id))
        .join(ResearchProject, ResearchOpportunity.project_id == ResearchProject.id)
        .where(ResearchProject.user_id == user.id)
    )
    opps_count = (await db.execute(opp_stmt)).scalar() or 0

    # Recent projects
    recent_p_res = await db.execute(
        select(ResearchProject)
        .where(ResearchProject.user_id == user.id)
        .order_by(desc(ResearchProject.created_at))
        .limit(5)
    )
    recent_projects = recent_p_res.scalars().all()

    # Recent activities
    act_res = await db.execute(
        select(ActivityLog)
        .where(ActivityLog.user_id == user.id)
        .order_by(desc(ActivityLog.created_at))
        .limit(8)
    )
    activities = act_res.scalars().all()

    return {
        "stats": {
            "active_projects": p_count,
            "papers_collected": papers_collected,
            "papers_analyzed": papers_analyzed,
            "opportunities_discovered": opps_count
        },
        "recent_projects": [
            {
                "id": p.id,
                "title": p.title,
                "domain": p.domain,
                "progress_percentage": p.progress_percentage,
                "status": p.status,
                "created_at": p.created_at.isoformat() if p.created_at else None
            }
            for p in recent_projects
        ],
        "activities": [
            {
                "id": a.id,
                "action_type": a.action_type,
                "description": a.description,
                "created_at": a.created_at.isoformat() if a.created_at else None
            }
            for a in activities
        ]
    }

