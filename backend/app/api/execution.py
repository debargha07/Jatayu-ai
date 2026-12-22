import asyncio
import json
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.events import broadcaster
from app.models.user import User
from app.models.project import ResearchProject
from app.agents.orchestrator import orchestrator, ACTIVE_PROJECT_SIGNALS
from app.api.deps import get_current_user

router = APIRouter(prefix="/projects/{project_id}", tags=["Research Execution"])

@router.post("/start")
async def start_research(
    project_id: str,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchProject).where(ResearchProject.id == project_id, ResearchProject.user_id == user.id)
    res = await db.execute(stmt)
    project = res.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if project.status == "running":
        return {"status": "already_running", "message": "Research pipeline is already active"}

    # Launch autonomous agent pipeline in background task
    background_tasks.add_task(orchestrator.run_pipeline, project_id)

    return {
        "status": "started",
        "project_id": project_id,
        "message": "Autonomous multi-agent research pipeline launched."
    }

@router.post("/pause")
async def pause_research(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    ACTIVE_PROJECT_SIGNALS[project_id] = "PAUSED"
    return {"status": "paused", "message": "Pipeline paused."}

@router.post("/resume")
async def resume_research(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    ACTIVE_PROJECT_SIGNALS[project_id] = "RUNNING"
    return {"status": "resumed", "message": "Pipeline resumed."}

@router.post("/cancel")
async def cancel_research(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    ACTIVE_PROJECT_SIGNALS[project_id] = "CANCELLED"
    return {"status": "cancelled", "message": "Pipeline cancellation requested."}

@router.get("/progress")
async def get_progress(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ResearchProject).where(ResearchProject.id == project_id, ResearchProject.user_id == user.id)
    res = await db.execute(stmt)
    project = res.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return {
        "id": project.id,
        "status": project.status,
        "current_stage": project.current_stage,
        "progress_percentage": project.progress_percentage,
        "total_papers_found": project.total_papers_found,
        "total_papers_analyzed": project.total_papers_analyzed,
        "total_gaps_found": project.total_gaps_found,
        "total_opportunities_found": project.total_opportunities_found
    }

@router.get("/events")
async def stream_events(project_id: str):
    """Server-Sent Events (SSE) stream for real-time live multi-agent updates."""
    queue = broadcaster.subscribe(project_id)

    async def event_generator():
        try:
            # Yield initial connection ping
            yield f"data: {json.dumps({'type': 'CONNECTED', 'project_id': project_id})}\n\n"
            while True:
                # Wait for next event or send keepalive
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=20.0)
                    yield f"data: {json.dumps(event)}\n\n"
                except asyncio.TimeoutError:
                    yield f": keepalive\n\n"
        finally:
            broadcaster.unsubscribe(project_id, queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream"
        }
    )

