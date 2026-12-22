import os
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.user import User
from app.models.project import ResearchProject
from app.models.report import GeneratedReport
from app.models.paper import ProjectPaper, Paper, PaperAnalysis
from app.schemas.report import ReportResponse, ReportCreate
from app.services.export_service import ExportService
from app.api.deps import get_current_user

router = APIRouter(tags=["Reports & Exports"])
export_service = ExportService()

@router.get("/projects/{project_id}/reports", response_model=List[ReportResponse])
async def list_reports(
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(GeneratedReport)
        .where(GeneratedReport.project_id == project_id)
        .order_by(desc(GeneratedReport.created_at))
    )
    res = await db.execute(stmt)
    reports = res.scalars().all()

    return [
        {
            "id": r.id,
            "project_id": r.project_id,
            "title": r.title,
            "report_type": r.report_type,
            "format": r.format,
            "content_markdown": r.content_markdown,
            "file_path": r.file_path,
            "metadata_summary": r.metadata_summary or {},
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in reports
    ]

@router.get("/reports/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(GeneratedReport).where(GeneratedReport.id == report_id)
    res = await db.execute(stmt)
    report = res.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return {
        "id": report.id,
        "project_id": report.project_id,
        "title": report.title,
        "report_type": report.report_type,
        "format": report.format,
        "content_markdown": report.content_markdown,
        "file_path": report.file_path,
        "metadata_summary": report.metadata_summary or {},
        "created_at": report.created_at.isoformat() if report.created_at else None
    }

@router.get("/projects/{project_id}/export/{export_format}")
async def export_project_data(
    project_id: str,
    export_format: str,  # bibtex, csv, markdown, pdf, docx
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Fetch project papers
    stmt = (
        select(Paper, PaperAnalysis)
        .join(ProjectPaper, ProjectPaper.paper_id == Paper.id)
        .outerjoin(PaperAnalysis, PaperAnalysis.paper_id == Paper.id)
        .where(ProjectPaper.project_id == project_id)
    )
    res = await db.execute(stmt)
    rows = res.all()

    papers_data = []
    for p, pa in rows:
        papers_data.append({
            "title": p.title,
            "doi": p.doi,
            "venue": p.venue,
            "publication_year": p.publication_year,
            "citation_count": p.citation_count,
            "primary_source": p.primary_source,
            "is_open_access": p.is_open_access,
            "authors": [{"name": a.name} for a in (p.authors or [])],
            "analysis": {
                "research_methodology": pa.research_methodology if pa else "",
                "proposed_model": pa.proposed_model if pa else "",
                "dataset": pa.dataset if pa else "",
                "evaluation_metrics": pa.evaluation_metrics if pa else [],
                "limitations": pa.limitations if pa else [],
                "future_work": pa.future_work if pa else []
            }
        })

    if export_format == "bibtex":
        bib = export_service.generate_bibtex(papers_data)
        return Response(content=bib, media_type="text/plain", headers={"Content-Disposition": f"attachment; filename=jatayu_citations_{project_id}.bib"})

    elif export_format == "csv":
        csv_str = export_service.generate_literature_matrix_csv(papers_data)
        return Response(content=csv_str, media_type="text/csv", headers={"Content-Disposition": f"attachment; filename=jatayu_matrix_{project_id}.csv"})

    elif export_format == "markdown":
        report_stmt = select(GeneratedReport).where(GeneratedReport.project_id == project_id).order_by(desc(GeneratedReport.created_at))
        report_res = await db.execute(report_stmt)
        rep = report_res.scalar_one_or_none()
        content = rep.content_markdown if rep else "# JATAYU Research Dossier\nNo dossier generated yet."
        return Response(content=content, media_type="text/markdown", headers={"Content-Disposition": f"attachment; filename=jatayu_report_{project_id}.md"})

    elif export_format == "pdf":
        pdf_path = os.path.join(export_service.storage_dir, f"report_{project_id}.pdf")
        if os.path.exists(pdf_path):
            return FileResponse(pdf_path, media_type="application/pdf", filename=f"jatayu_intelligence_{project_id}.pdf")
        else:
            raise HTTPException(status_code=404, detail="PDF report not yet compiled")

    elif export_format == "docx":
        docx_path = os.path.join(export_service.storage_dir, f"report_{project_id}.docx")
        if os.path.exists(docx_path):
            return FileResponse(docx_path, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", filename=f"jatayu_intelligence_{project_id}.docx")
        else:
            raise HTTPException(status_code=404, detail="Word DOCX report not yet compiled")

    raise HTTPException(status_code=400, detail=f"Unsupported format: {export_format}")

