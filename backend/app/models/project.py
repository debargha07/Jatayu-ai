import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class ResearchProject(Base):
    __tablename__ = "research_projects"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    domain = Column(String(255), nullable=False)
    topic = Column(String(500), nullable=False)
    research_question = Column(Text, nullable=True)
    problem_statement = Column(Text, nullable=True)
    keywords = Column(JSON, default=list)
    objective = Column(String(100), default="find_research_gaps")
    # 'explore_domain', 'literature_review', 'find_research_gaps', 'compare_methodologies', 'discover_direction', 'implementation_opportunities'
    status = Column(String(50), default="draft")  # draft, planning, running, paused, completed, failed
    progress_percentage = Column(Float, default=0.0)
    current_stage = Column(String(100), default="idle")
    total_papers_found = Column(Integer, default=0)
    total_papers_analyzed = Column(Integer, default=0)
    total_gaps_found = Column(Integer, default=0)
    total_opportunities_found = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="projects")
    scope = relationship("ResearchScope", back_populates="project", uselist=False, cascade="all, delete-orphan")
    queries = relationship("SearchQuery", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("ResearchTask", back_populates="project", cascade="all, delete-orphan")
    agent_executions = relationship("AgentExecution", back_populates="project", cascade="all, delete-orphan")
    papers = relationship("ProjectPaper", back_populates="project", cascade="all, delete-orphan")
    gaps = relationship("ResearchGap", back_populates="project", cascade="all, delete-orphan")
    opportunities = relationship("ResearchOpportunity", back_populates="project", cascade="all, delete-orphan")
    themes = relationship("ResearchTheme", back_populates="project", cascade="all, delete-orphan")
    blueprints = relationship("ResearchBlueprint", back_populates="project", cascade="all, delete-orphan")
    literature_reviews = relationship("LiteratureReview", back_populates="project", cascade="all, delete-orphan")
    reports = relationship("GeneratedReport", back_populates="project", cascade="all, delete-orphan")
    chats = relationship("ResearchChat", back_populates="project", cascade="all, delete-orphan")

class ResearchScope(Base):
    __tablename__ = "research_scopes"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, unique=True)
    year_start = Column(Integer, default=2019)
    year_end = Column(Integer, default=2025)
    min_relevance_score = Column(Float, default=0.6)
    preferred_sources = Column(JSON, default=lambda: ["OpenAlex", "arXiv", "Crossref", "Semantic Scholar", "PubMed"])
    include_reviews = Column(Boolean, default=True)
    include_conferences = Column(Boolean, default=True)
    include_preprints = Column(Boolean, default=True)
    prefer_open_access = Column(Boolean, default=True)
    max_papers = Column(Integer, default=30)
    language = Column(String(50), default="en")

    # Resource constraints for feasibility recommendations
    computational_resources = Column(String(100), default="single_gpu")  # cpu_only, single_gpu, multi_gpu, cluster
    available_datasets = Column(Text, nullable=True)
    preferred_languages = Column(JSON, default=lambda: ["Python", "PyTorch"])
    hardware_specs = Column(String(255), nullable=True)
    time_available_months = Column(Integer, default=6)
    research_experience = Column(String(50), default="intermediate")

    project = relationship("ResearchProject", back_populates="scope")

class SearchQuery(Base):
    __tablename__ = "search_queries"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    query_text = Column(String(500), nullable=False)
    query_type = Column(String(50), default="broad")  # broad, focused, methodology, comparative, gap_exploration
    target_source = Column(String(50), default="all")  # all, openalex, arxiv, crossref, semantic_scholar, pubmed
    generated_by = Column(String(100), default="planner_agent")
    synonyms_used = Column(JSON, default=list)
    results_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="queries")

class ResearchTask(Base):
    __tablename__ = "research_tasks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_name = Column(String(100), nullable=False)
    task_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="pending")  # pending, running, completed, failed, paused
    stage_index = Column(Integer, default=0)
    total_items = Column(Integer, default=0)
    completed_items = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="tasks")

class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_id = Column(String(50), nullable=False)  # agent_1_planner, agent_2_discovery, etc.
    agent_name = Column(String(100), nullable=False)
    action = Column(String(255), nullable=False)
    details = Column(JSON, default=dict)
    status = Column(String(50), default="in_progress")
    execution_time_ms = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="agent_executions")

class ResearchSource(Base):
    __tablename__ = "research_sources"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False)
    display_name = Column(String(255), nullable=False)
    api_url = Column(String(500), nullable=False)
    is_active = Column(Boolean, default=True)
    requires_key = Column(Boolean, default=False)
    is_configured = Column(Boolean, default=True)
    rate_limit_per_minute = Column(Integer, default=60)
    description = Column(Text, nullable=True)

