import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class ResearchTheme(Base):
    __tablename__ = "research_themes"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    paper_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="themes")

class ResearchGap(Base):
    __tablename__ = "research_gaps"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    # A. Methodological, B. Dataset, C. Evaluation, D. Generalization, E. Interpretability,
    # F. Computational efficiency, G. Real-world deployment, H. Cross-domain integration,
    # I. Theoretical, J. Reproducibility, K. Ethical & privacy, L. Underexplored populations/environments
    
    gap_nature = Column(String(50), default="inferred")  # explicit_limitation, inferred, unexplored_combination, conflicting_evidence
    supporting_paper_count = Column(Integer, default=0)
    evidence_from_limitations = Column(Text, nullable=True)
    evidence_from_methodology = Column(Text, nullable=True)
    what_existing_attempted = Column(Text, nullable=True)
    what_remains_unexplored = Column(Text, nullable=True)
    why_it_matters = Column(Text, nullable=True)
    research_impact = Column(String(50), default="high")  # transformative, high, moderate, niche
    confidence_level = Column(Float, default=0.85)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="gaps")
    evidence = relationship("GapEvidence", back_populates="gap", cascade="all, delete-orphan")
    opportunities = relationship("ResearchOpportunity", back_populates="gap")

class GapEvidence(Base):
    __tablename__ = "gap_evidence"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    gap_id = Column(String(36), ForeignKey("research_gaps.id", ondelete="CASCADE"), nullable=False, index=True)
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    evidence_text = Column(Text, nullable=False)
    section_reference = Column(String(255), nullable=True)
    evidence_type = Column(String(50), default="limitation")  # limitation, future_work, methodology_omission, conflicting_result

    gap = relationship("ResearchGap", back_populates="evidence")
    paper = relationship("Paper")

class ResearchOpportunity(Base):
    __tablename__ = "research_opportunities"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    gap_id = Column(String(36), ForeignKey("research_gaps.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(500), nullable=False)
    research_problem = Column(Text, nullable=False)
    motivation = Column(Text, nullable=False)
    novelty_hypothesis = Column(Text, nullable=False)
    proposed_solution = Column(Text, nullable=False)
    suggested_methodology = Column(Text, nullable=False)
    potential_model_architecture = Column(Text, nullable=True)
    suitable_datasets = Column(JSON, default=list)
    required_tools = Column(JSON, default=list)
    experimental_design = Column(Text, nullable=True)
    baselines_for_comparison = Column(JSON, default=list)
    evaluation_metrics = Column(JSON, default=list)
    expected_contribution = Column(Text, nullable=True)
    
    # Levels and metrics
    implementation_level = Column(String(50), default="intermediate")  # beginner, intermediate, advanced
    implementation_complexity = Column(String(50), default="moderate")  # low, moderate, high, very_high
    estimated_timeline_months = Column(Integer, default=6)
    resource_requirements = Column(Text, nullable=True)
    potential_risks = Column(JSON, default=list)
    
    # Transparent multi-dimensional scoring (0.0 to 1.0)
    gap_strength_score = Column(Float, default=0.8)
    novelty_score = Column(Float, default=0.8)
    feasibility_score = Column(Float, default=0.75)
    significance_score = Column(Float, default=0.85)
    resource_compatibility_score = Column(Float, default=0.8)
    overall_score = Column(Float, default=0.8)
    scoring_rationale = Column(Text, nullable=True)

    # Novelty validation from Agent 9
    novelty_status = Column(String(100), default="strongly_differentiated")
    # 'strongly_differentiated', 'potentially_novel', 'closely_related_prior_work_found', 'novelty_uncertain'
    novelty_evidence = Column(Text, nullable=True)
    prior_art_citations = Column(JSON, default=list)
    weak_hypothesis_warnings = Column(JSON, default=list)
    is_saved = Column(Boolean, default=False)
    is_rejected = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="opportunities")
    gap = relationship("ResearchGap", back_populates="opportunities")
    evidence = relationship("OpportunityEvidence", back_populates="opportunity", cascade="all, delete-orphan")
    blueprints = relationship("ResearchBlueprint", back_populates="opportunity")

class OpportunityEvidence(Base):
    __tablename__ = "opportunity_evidence"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    opportunity_id = Column(String(36), ForeignKey("research_opportunities.id", ondelete="CASCADE"), nullable=False, index=True)
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    connection_type = Column(String(50), default="supports_need")  # supports_need, baseline_source, dataset_source, theoretical_basis

    opportunity = relationship("ResearchOpportunity", back_populates="evidence")
    paper = relationship("Paper")

class ResearchBlueprint(Base):
    __tablename__ = "research_blueprints"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    opportunity_id = Column(String(36), ForeignKey("research_opportunities.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(500), nullable=False)
    abstract = Column(Text, nullable=True)
    sections = Column(JSON, default=dict)
    # {
    #   "introduction": "...", "background": "...", "problem_statement": "...",
    #   "research_motivation": "...", "research_objectives": "...", "research_questions": "...",
    #   "hypotheses": "...", "related_work": "...", "identified_research_gap": "...",
    #   "proposed_methodology": "...", "proposed_architecture": "...", "dataset_selection": "...",
    #   "experimental_setup": "...", "evaluation_metrics": "...", "expected_contributions": "...",
    #   "limitations": "...", "timeline": "...", "references": "..."
    # }
    mermaid_diagram = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="blueprints")
    opportunity = relationship("ResearchOpportunity", back_populates="blueprints")

class LiteratureReview(Base):
    __tablename__ = "literature_reviews"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    thematic_groups = Column(JSON, default=list)
    chronological_analysis = Column(JSON, default=list)
    methodology_comparison_table = Column(JSON, default=list)
    critical_synthesis = Column(Text, nullable=True)
    research_evolution = Column(Text, nullable=True)
    contradictory_findings = Column(JSON, default=list)
    references_list = Column(JSON, default=list)
    citation_style = Column(String(50), default="IEEE")  # IEEE, APA, BibTeX
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="literature_reviews")
    citations = relationship("Citation", back_populates="literature_review", cascade="all, delete-orphan")

class Citation(Base):
    __tablename__ = "citations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    literature_review_id = Column(String(36), ForeignKey("literature_reviews.id", ondelete="CASCADE"), nullable=False, index=True)
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    citation_key = Column(String(100), nullable=False)  # e.g., "[1]" or "(Vaswani et al., 2017)"
    formatted_citation = Column(Text, nullable=False)

    literature_review = relationship("LiteratureReview", back_populates="citations")
    paper = relationship("Paper")

