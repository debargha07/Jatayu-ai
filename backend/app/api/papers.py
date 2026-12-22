import os
import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.core.config import settings
from app.models.user import User
from app.models.project import ResearchProject
from app.models.paper import Paper, ProjectPaper, PaperAuthor, PaperKeyword, PaperAnalysis, PaperChunk
from app.schemas.paper import PaperResponse, PaperAnalysisResponse
from app.services.pdf_processor import PDFProcessor
from app.agents.analyzer import IndividualPaperAnalyzerAgent
from app.api.deps import get_current_user

router = APIRouter(tags=["Research Papers"])
pdf_processor = PDFProcessor()
paper_analyzer = IndividualPaperAnalyzerAgent()

@router.get("/projects/{project_id}/papers", response_model=List[PaperResponse])
async def list_project_papers(
    project_id: str,
    search: Optional[str] = None,
    min_year: Optional[int] = None,
    open_access_only: Optional[bool] = False,
    is_review: Optional[bool] = None,
    sort_by: Optional[str] = "relevance",  # relevance, citations, year
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(ProjectPaper, Paper)
        .join(Paper, ProjectPaper.paper_id == Paper.id)
        .where(ProjectPaper.project_id == project_id)
    )

    if open_access_only:
        stmt = stmt.where(Paper.is_open_access == True)
    if min_year:
        stmt = stmt.where(Paper.publication_year >= min_year)
    if is_review is not None:
        stmt = stmt.where(Paper.is_review_paper == is_review)

    if sort_by == "citations":
        stmt = stmt.order_by(desc(Paper.citation_count))
    elif sort_by == "year":
        stmt = stmt.order_by(desc(Paper.publication_year))
    else:
        stmt = stmt.order_by(desc(ProjectPaper.relevance_score))

    res = await db.execute(stmt)
    rows = res.all()

    output = []
    for pp, paper in rows:
        if search:
            s_low = search.lower()
            if s_low not in paper.title.lower() and (not paper.abstract or s_low not in paper.abstract.lower()):
                continue

        # Fetch authors
        auth_res = await db.execute(select(PaperAuthor).where(PaperAuthor.paper_id == paper.id))
        authors = auth_res.scalars().all()

        # Fetch keywords
        kw_res = await db.execute(select(PaperKeyword).where(PaperKeyword.paper_id == paper.id))
        keywords = kw_res.scalars().all()

        # Fetch analysis
        an_res = await db.execute(select(PaperAnalysis).where(PaperAnalysis.paper_id == paper.id))
        analysis = an_res.scalar_one_or_none()

        output.append({
            "id": paper.id,
            "doi": paper.doi,
            "title": paper.title,
            "abstract": paper.abstract,
            "publication_year": paper.publication_year,
            "publication_date": paper.publication_date,
            "venue": paper.venue,
            "citation_count": paper.citation_count,
            "primary_source": paper.primary_source,
            "landing_page_url": paper.landing_page_url,
            "pdf_url": paper.pdf_url,
            "is_open_access": paper.is_open_access,
            "open_access_status": paper.open_access_status,
            "is_review_paper": paper.is_review_paper,
            "is_full_text_available": paper.is_full_text_available,
            "full_text_extraction_status": paper.full_text_extraction_status,
            "relevance_score": pp.relevance_score,
            "relevance_rationale": pp.relevance_rationale,
            "is_bookmarked": pp.is_bookmarked,
            "authors": [{"name": a.name, "affiliation": a.affiliation, "orcid": a.orcid} for a in authors],
            "keywords": [k.keyword for k in keywords],
            "analysis": {
                "research_problem": analysis.research_problem,
                "research_objectives": analysis.research_objectives,
                "research_motivation": analysis.research_motivation,
                "research_hypothesis": analysis.research_hypothesis,
                "research_methodology": analysis.research_methodology,
                "proposed_model": analysis.proposed_model,
                "dataset": analysis.dataset,
                "sample_size": analysis.sample_size,
                "experimental_setup": analysis.experimental_setup,
                "evaluation_metrics": analysis.evaluation_metrics or [],
                "major_findings": analysis.major_findings or [],
                "performance_results": analysis.performance_results or {},
                "limitations": analysis.limitations or [],
                "future_work": analysis.future_work or [],
                "claimed_contributions": analysis.claimed_contributions or [],
                "research_assumptions": analysis.research_assumptions or [],
                "reproducibility_info": analysis.reproducibility_info,
                "evidence_citations": analysis.evidence_citations or {},
                "confidence_score": analysis.confidence_score or 0.85,
                "analysis_scope": analysis.analysis_scope or "abstract_only"
            } if analysis else None
        })

    return output

@router.get("/papers/{paper_id}", response_model=PaperResponse)
async def get_paper(
    paper_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    paper_res = await db.execute(select(Paper).where(Paper.id == paper_id))
    paper = paper_res.scalar_one_or_none()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    auth_res = await db.execute(select(PaperAuthor).where(PaperAuthor.paper_id == paper.id))
    authors = auth_res.scalars().all()

    kw_res = await db.execute(select(PaperKeyword).where(PaperKeyword.paper_id == paper.id))
    keywords = kw_res.scalars().all()

    an_res = await db.execute(select(PaperAnalysis).where(PaperAnalysis.paper_id == paper.id))
    analysis = an_res.scalar_one_or_none()

    return {
        "id": paper.id,
        "doi": paper.doi,
        "title": paper.title,
        "abstract": paper.abstract,
        "publication_year": paper.publication_year,
        "publication_date": paper.publication_date,
        "venue": paper.venue,
        "citation_count": paper.citation_count,
        "primary_source": paper.primary_source,
        "landing_page_url": paper.landing_page_url,
        "pdf_url": paper.pdf_url,
        "is_open_access": paper.is_open_access,
        "open_access_status": paper.open_access_status,
        "is_review_paper": paper.is_review_paper,
        "is_full_text_available": paper.is_full_text_available,
        "full_text_extraction_status": paper.full_text_extraction_status,
        "authors": [{"name": a.name, "affiliation": a.affiliation, "orcid": a.orcid} for a in authors],
        "keywords": [k.keyword for k in keywords],
        "analysis": {
            "research_problem": analysis.research_problem,
            "research_objectives": analysis.research_objectives,
            "research_motivation": analysis.research_motivation,
            "research_hypothesis": analysis.research_hypothesis,
            "research_methodology": analysis.research_methodology,
            "proposed_model": analysis.proposed_model,
            "dataset": analysis.dataset,
            "sample_size": analysis.sample_size,
            "experimental_setup": analysis.experimental_setup,
            "evaluation_metrics": analysis.evaluation_metrics or [],
            "major_findings": analysis.major_findings or [],
            "performance_results": analysis.performance_results or {},
            "limitations": analysis.limitations or [],
            "future_work": analysis.future_work or [],
            "claimed_contributions": analysis.claimed_contributions or [],
            "research_assumptions": analysis.research_assumptions or [],
            "reproducibility_info": analysis.reproducibility_info,
            "evidence_citations": analysis.evidence_citations or {},
            "confidence_score": analysis.confidence_score or 0.85,
            "analysis_scope": analysis.analysis_scope or "abstract_only"
        } if analysis else None
    }

@router.post("/papers/{paper_id}/bookmark")
async def toggle_bookmark(
    paper_id: str,
    project_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ProjectPaper).where(ProjectPaper.project_id == project_id, ProjectPaper.paper_id == paper_id)
    res = await db.execute(stmt)
    pp = res.scalar_one_or_none()
    if not pp:
        raise HTTPException(status_code=404, detail="Paper not associated with project")

    pp.is_bookmarked = not pp.is_bookmarked
    await db.commit()
    return {"status": "success", "is_bookmarked": pp.is_bookmarked}

@router.post("/projects/{project_id}/upload")
async def upload_pdf(
    project_id: str,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload and process a user-provided scientific PDF paper."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF documents are supported")

    content = await file.read()
    if len(content) > settings.UPLOAD_MAX_BYTES:
        raise HTTPException(status_code=400, detail="File exceeds maximum size limit (50MB)")

    # Save PDF
    file_id = str(uuid.uuid4())
    filename = f"user_{file_id}_{file.filename}"
    file_path = os.path.join(settings.STORAGE_DIR, "papers", filename)
    with open(file_path, "wb") as f:
        f.write(content)

    # Extract text with PyMuPDF
    extraction = pdf_processor.extract_text_and_sections(file_path)
    sections = extraction.get("sections", [])
    chunks = pdf_processor.chunk_document(sections)

    # Extract title heuristic
    title = file.filename.replace(".pdf", "").replace("_", " ").title()
    abstract_text = ""
    for s in sections:
        if "abstract" in s.get("section_name", "").lower():
            abstract_text = s.get("content", "")
            break

    # Create Paper record
    paper = Paper(
        title=title,
        abstract=abstract_text or extraction.get("extracted_text", "")[:600],
        venue="User Uploaded Document",
        primary_source="Upload",
        local_pdf_path=file_path,
        is_open_access=True,
        is_full_text_available=True,
        full_text_extracted=extraction.get("extracted_text", "")[:10000],
        full_text_extraction_status="extracted"
    )
    db.add(paper)
    await db.flush()

    # Link to Project
    pp = ProjectPaper(
        project_id=project_id,
        paper_id=paper.id,
        relevance_score=0.95,
        relevance_rationale="Direct user-uploaded research paper"
    )
    db.add(pp)

    # Analyze paper
    context = {"papers": [{
        "id": paper.id,
        "title": paper.title,
        "abstract": paper.abstract,
        "full_text_extracted": paper.full_text_extracted,
        "is_full_text_available": True,
        "venue": paper.venue
    }]}
    analysis_res = await paper_analyzer.execute(project_id, context)
    analyzed_p = analysis_res.get("papers", [{}])[0].get("analysis", {})

    pa = PaperAnalysis(
        paper_id=paper.id,
        analysis_scope="full_text",
        research_problem=analyzed_p.get("research_problem"),
        research_methodology=analyzed_p.get("research_methodology"),
        proposed_model=analyzed_p.get("proposed_model"),
        dataset=analyzed_p.get("dataset"),
        evaluation_metrics=analyzed_p.get("evaluation_metrics", []),
        major_findings=analyzed_p.get("major_findings", []),
        limitations=analyzed_p.get("limitations", []),
        future_work=analyzed_p.get("future_work", []),
        confidence_score=0.92
    )
    db.add(pa)

    # Save chunks
    for c in chunks:
        chunk_obj = PaperChunk(
            paper_id=paper.id,
            chunk_index=c.get("chunk_index", 0),
            section_name=c.get("section_name", "Body"),
            content=c.get("content", ""),
            page_number=c.get("page_number", 1),
            token_count=c.get("token_count", 0)
        )
        db.add(chunk_obj)

    await db.commit()

    return {
        "status": "success",
        "paper_id": paper.id,
        "title": paper.title,
        "sections_count": len(sections),
        "chunks_count": len(chunks)
    }

