from typing import Optional, List, Dict, Any
from pydantic import BaseModel

class GapEvidenceResponse(BaseModel):
    id: str
    paper_id: str
    paper_title: Optional[str] = None
    evidence_text: str
    section_reference: Optional[str] = None
    evidence_type: str

class ResearchGapResponse(BaseModel):
    id: str
    title: str
    description: str
    category: str
    gap_nature: str
    supporting_paper_count: int
    evidence_from_limitations: Optional[str] = None
    evidence_from_methodology: Optional[str] = None
    what_existing_attempted: Optional[str] = None
    what_remains_unexplored: Optional[str] = None
    why_it_matters: Optional[str] = None
    research_impact: str
    confidence_level: float
    evidence: List[GapEvidenceResponse] = []

class ResearchOpportunityResponse(BaseModel):
    id: str
    gap_id: Optional[str] = None
    title: str
    research_problem: str
    motivation: str
    novelty_hypothesis: str
    proposed_solution: str
    suggested_methodology: str
    potential_model_architecture: Optional[str] = None
    suitable_datasets: List[str] = []
    required_tools: List[str] = []
    experimental_design: Optional[str] = None
    baselines_for_comparison: List[str] = []
    evaluation_metrics: List[str] = []
    expected_contribution: Optional[str] = None
    
    implementation_level: str
    implementation_complexity: str
    estimated_timeline_months: int
    resource_requirements: Optional[str] = None
    potential_risks: List[str] = []
    
    gap_strength_score: float
    novelty_score: float
    feasibility_score: float
    significance_score: float
    resource_compatibility_score: float
    overall_score: float
    scoring_rationale: Optional[str] = None
    
    novelty_status: str
    novelty_evidence: Optional[str] = None
    prior_art_citations: List[str] = []
    weak_hypothesis_warnings: List[str] = []
    is_saved: bool = False
    is_rejected: bool = False

class ResearchBlueprintResponse(BaseModel):
    id: str
    title: str
    abstract: Optional[str] = None
    sections: Dict[str, str] = {}
    mermaid_diagram: Optional[str] = None

class LiteratureReviewResponse(BaseModel):
    id: str
    title: str
    thematic_groups: List[Dict[str, Any]] = []
    chronological_analysis: List[Dict[str, Any]] = []
    methodology_comparison_table: List[Dict[str, Any]] = []
    critical_synthesis: Optional[str] = None
    research_evolution: Optional[str] = None
    contradictory_findings: List[Dict[str, Any]] = []
    references_list: List[Dict[str, Any]] = []
    citation_style: str

