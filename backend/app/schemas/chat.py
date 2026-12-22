from typing import Optional, List, Dict, Any
from pydantic import BaseModel

class ChatMessageCreate(BaseModel):
    content: str
    paper_id: Optional[str] = None
    chat_scope: Optional[str] = "project"  # project, paper, literature, gap

class SourceCitation(BaseModel):
    paper_id: str
    title: str
    doi: Optional[str] = None
    venue: Optional[str] = None
    year: Optional[int] = None
    section: Optional[str] = None
    excerpt: Optional[str] = None

class ChatMessageResponse(BaseModel):
    id: str
    sender: str
    content: str
    sources_cited: List[SourceCitation] = []
    created_at: Any

