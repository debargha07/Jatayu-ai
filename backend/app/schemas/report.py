from typing import Optional, Dict, Any
from pydantic import BaseModel

class ReportCreate(BaseModel):
    title: Optional[str] = None
    report_type: Optional[str] = "full_intelligence"  # full_intelligence, executive_summary, gap_analysis, opportunity_brief
    format: Optional[str] = "markdown"  # pdf, docx, markdown, bibtex, csv

class ReportResponse(BaseModel):
    id: str
    project_id: str
    title: str
    report_type: str
    format: str
    content_markdown: Optional[str] = None
    file_path: Optional[str] = None
    metadata_summary: Dict[str, Any] = {}
    created_at: Any

