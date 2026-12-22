from typing import Optional, List, Dict, Any
from pydantic import BaseModel

class AuthorSchema(BaseModel):
    name: str
    affiliation: Optional[str] = None
    orcid: Optional[str] = None

class PaperAnalysisResponse(BaseModel):
    research_problem: Optional[str] = None
    research_objectives: Optional[str] = None
    research_motivation: Optional[str] = None
    research_hypothesis: Optional[str] = None
    research_methodology: Optional[str] = None
    proposed_model: Optional[str] = None
    dataset: Optional[str] = None
    sample_size: Optional[str] = None
    experimental_setup: Optional[str] = None
    evaluation_metrics: List[str] = []
    major_findings: List[str] = []
    performance_results: Dict[str, Any] = {}
    limitations: List[str] = []
    future_work: List[str] = []
    claimed_contributions: List[str] = []
    research_assumptions: List[str] = []
    reproducibility_info: Optional[str] = None
    evidence_citations: Dict[str, Any] = {}
    confidence_score: float = 0.85
    analysis_scope: str = "abstract_only"

class PaperResponse(BaseModel):
    id: str
    doi: Optional[str] = None
    title: str
    abstract: Optional[str] = None
    publication_year: Optional[int] = None
    publication_date: Optional[str] = None
    venue: Optional[str] = None
    citation_count: int = 0
    primary_source: str = "OpenAlex"
    landing_page_url: Optional[str] = None
    pdf_url: Optional[str] = None
    is_open_access: bool = False
    open_access_status: str = "unknown"
    is_review_paper: bool = False
    is_full_text_available: bool = False
    full_text_extraction_status: str = "pending"
    relevance_score: Optional[float] = None
    relevance_rationale: Optional[str] = None
    is_bookmarked: bool = False
    authors: List[AuthorSchema] = []
    keywords: List[str] = []
    analysis: Optional[PaperAnalysisResponse] = None

class PaperAnalysisRequest(BaseModel):
    force_reanalyze: Optional[bool] = False

