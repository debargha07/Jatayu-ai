from typing import Optional, List, Any
from pydantic import BaseModel

class ResearchScopeCreate(BaseModel):
    year_start: Optional[int] = 2019
    year_end: Optional[int] = 2025
    min_relevance_score: Optional[float] = 0.6
    preferred_sources: Optional[List[str]] = ["OpenAlex", "arXiv", "Crossref", "Semantic Scholar", "PubMed"]
    include_reviews: Optional[bool] = True
    include_conferences: Optional[bool] = True
    include_preprints: Optional[bool] = True
    prefer_open_access: Optional[bool] = True
    max_papers: Optional[int] = 30
    language: Optional[str] = "en"
    
    # Resource constraints
    computational_resources: Optional[str] = "single_gpu"
    available_datasets: Optional[str] = None
    preferred_languages: Optional[List[str]] = ["Python", "PyTorch"]
    hardware_specs: Optional[str] = None
    time_available_months: Optional[int] = 6
    research_experience: Optional[str] = "intermediate"

class ProjectCreate(BaseModel):
    title: str
    domain: str
    topic: str
    research_question: Optional[str] = None
    problem_statement: Optional[str] = None
    keywords: Optional[List[str]] = []
    objective: Optional[str] = "find_research_gaps"
    scope: Optional[ResearchScopeCreate] = None

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    domain: Optional[str] = None
    topic: Optional[str] = None
    research_question: Optional[str] = None
    problem_statement: Optional[str] = None
    keywords: Optional[List[str]] = None
    objective: Optional[str] = None
    status: Optional[str] = None

class ProjectResponse(BaseModel):
    id: str
    user_id: str
    title: str
    domain: str
    topic: str
    research_question: Optional[str] = None
    problem_statement: Optional[str] = None
    keywords: List[str] = []
    objective: str
    status: str
    progress_percentage: float
    current_stage: str
    total_papers_found: int
    total_papers_analyzed: int
    total_gaps_found: int
    total_opportunities_found: int
    created_at: Any
    updated_at: Any
    scope: Optional[dict] = None

class TaskStatusResponse(BaseModel):
    id: str
    agent_name: str
    task_name: str
    description: Optional[str]
    status: str
    stage_index: int
    total_items: int
    completed_items: int
    error_message: Optional[str] = None

