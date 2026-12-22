from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.user import User
from app.models.project import ResearchProject
from app.models.chat import ResearchChat, ChatMessage
from app.models.paper import Paper, ProjectPaper, PaperAnalysis, PaperChunk
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse, SourceCitation
from app.services.llm import LLMService
from app.api.deps import get_current_user

router = APIRouter(prefix="/projects/{project_id}/chat", tags=["AI Research Chat"])
llm_service = LLMService()

@router.get("", response_model=List[ChatMessageResponse])
async def get_chat_history(
    project_id: str,
    chat_scope: Optional[str] = "project",
    paper_id: Optional[str] = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(ResearchChat)
        .where(
            ResearchChat.project_id == project_id,
            ResearchChat.chat_scope == chat_scope
        )
    )
    if paper_id:
        stmt = stmt.where(ResearchChat.paper_id == paper_id)

    chat_res = await db.execute(stmt)
    chat = chat_res.scalar_one_or_none()
    if not chat:
        return []

    msg_stmt = (
        select(ChatMessage)
        .where(ChatMessage.chat_id == chat.id)
        .order_by(ChatMessage.created_at)
    )
    msg_res = await db.execute(msg_stmt)
    messages = msg_res.scalars().all()

    return [
        {
            "id": m.id,
            "sender": m.sender,
            "content": m.content,
            "sources_cited": [
                SourceCitation(**sc) if isinstance(sc, dict) else sc for sc in (m.sources_cited or [])
            ],
            "created_at": m.created_at.isoformat() if m.created_at else None
        }
        for m in messages
    ]

@router.post("", response_model=ChatMessageResponse)
async def send_chat_message(
    project_id: str,
    req: ChatMessageCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Verify project
    p_stmt = select(ResearchProject).where(ResearchProject.id == project_id)
    project = (await db.execute(p_stmt)).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Find or create chat session
    chat_stmt = (
        select(ResearchChat)
        .where(
            ResearchChat.project_id == project_id,
            ResearchChat.chat_scope == req.chat_scope,
            ResearchChat.paper_id == req.paper_id
        )
    )
    chat = (await db.execute(chat_stmt)).scalar_one_or_none()
    if not chat:
        chat = ResearchChat(
            project_id=project_id,
            paper_id=req.paper_id,
            chat_scope=req.chat_scope,
            title=f"Chat: {req.chat_scope.title()}"
        )
        db.add(chat)
        await db.flush()

    # Save user message
    user_msg = ChatMessage(
        chat_id=chat.id,
        sender="user",
        content=req.content,
        sources_cited=[]
    )
    db.add(user_msg)
    await db.flush()

    # Retrieve context for RAG
    evidence_chunks: List[str] = []
    cited_sources: List[dict] = []

    if req.paper_id:
        # Paper-level chat
        paper_res = await db.execute(select(Paper).where(Paper.id == req.paper_id))
        target_paper = paper_res.scalar_one_or_none()
        if target_paper:
            an_res = await db.execute(select(PaperAnalysis).where(PaperAnalysis.paper_id == target_paper.id))
            pa = an_res.scalar_one_or_none()
            scope_mode = target_paper.full_text_extraction_status
            evidence_chunks.append(
                f"Document: \"{target_paper.title}\" (Analysis Scope: {scope_mode})\n"
                f"Abstract: {target_paper.abstract}\n"
                f"Methodology: {pa.research_methodology if pa else 'N/A'}\n"
                f"Model: {pa.proposed_model if pa else 'N/A'}\n"
                f"Limitations: {', '.join(pa.limitations or []) if pa else 'N/A'}\n"
                f"Future Work: {', '.join(pa.future_work or []) if pa else 'N/A'}"
            )
            cited_sources.append({
                "paper_id": target_paper.id,
                "title": target_paper.title,
                "doi": target_paper.doi,
                "venue": target_paper.venue,
                "year": target_paper.publication_year,
                "section": "Paper Analysis & Metadata",
                "excerpt": (target_paper.abstract or "")[:150]
            })
    else:
        # Project-level RAG: Retrieve top relevant papers
        papers_stmt = (
            select(Paper, PaperAnalysis)
            .join(ProjectPaper, ProjectPaper.paper_id == Paper.id)
            .outerjoin(PaperAnalysis, PaperAnalysis.paper_id == Paper.id)
            .where(ProjectPaper.project_id == project_id)
            .order_by(desc(ProjectPaper.relevance_score))
            .limit(6)
        )
        p_rows = (await db.execute(papers_stmt)).all()
        for p, pa in p_rows:
            scope_mode = "Full Text" if p.is_full_text_available else "Abstract Only"
            evidence_chunks.append(
                f"Paper: \"{p.title}\" ({p.publication_year}, {p.venue}) [{scope_mode}]\n"
                f"Abstract: {p.abstract or 'N/A'}\n"
                f"Methodology: {pa.research_methodology if pa else 'N/A'}\n"
                f"Limitations: {', '.join(pa.limitations or []) if pa else 'N/A'}\n"
            )
            cited_sources.append({
                "paper_id": p.id,
                "title": p.title,
                "doi": p.doi,
                "venue": p.venue,
                "year": p.publication_year,
                "section": scope_mode,
                "excerpt": (p.abstract or "")[:150]
            })

    system_prompt = (
        "You are JATAYU, an autonomous scientific research intelligence assistant. "
        "Answer the researcher's query strictly based on the provided evidence corpus. "
        "Always cite specific papers by title or reference. "
        "If a paper only has abstract availability, explicitly state that analysis is based on abstract metadata. "
        "Never fabricate nonexistent papers or citations."
    )

    user_prompt = f"""
    Researcher Query: {req.content}

    Retrieved Research Evidence:
    {chr(10).join(evidence_chunks)}

    Provide a precise, scientific, and actionable answer citing the supporting papers.
    """

    assistant_reply = await llm_service.generate_text(system_prompt, user_prompt)

    assistant_msg = ChatMessage(
        chat_id=chat.id,
        sender="assistant",
        content=assistant_reply,
        sources_cited=cited_sources[:3]  # attach primary citations
    )
    db.add(assistant_msg)
    await db.commit()

    return {
        "id": assistant_msg.id,
        "sender": assistant_msg.sender,
        "content": assistant_msg.content,
        "sources_cited": [SourceCitation(**sc) for sc in assistant_msg.sources_cited],
        "created_at": assistant_msg.created_at.isoformat()
    }

