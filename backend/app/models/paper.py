import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class Paper(Base):
    __tablename__ = "papers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    doi = Column(String(255), unique=True, nullable=True, index=True)
    title = Column(String(1000), nullable=False, index=True)
    abstract = Column(Text, nullable=True)
    publication_year = Column(Integer, nullable=True, index=True)
    publication_date = Column(String(50), nullable=True)
    venue = Column(String(500), nullable=True)  # journal or conference
    citation_count = Column(Integer, default=0)
    primary_source = Column(String(100), default="OpenAlex")  # OpenAlex, arXiv, Crossref, Semantic Scholar, PubMed
    landing_page_url = Column(String(1000), nullable=True)
    pdf_url = Column(String(1000), nullable=True)
    local_pdf_path = Column(String(1000), nullable=True)
    is_open_access = Column(Boolean, default=False)
    open_access_status = Column(String(50), default="unknown")  # gold, green, bronze, hybrid, closed
    is_review_paper = Column(Boolean, default=False)
    is_full_text_available = Column(Boolean, default=False)
    full_text_extracted = Column(Text, nullable=True)
    full_text_extraction_status = Column(String(50), default="pending")  # pending, extracted, abstract_only, failed
    retrieved_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    authors = relationship("PaperAuthor", back_populates="paper", cascade="all, delete-orphan")
    keywords = relationship("PaperKeyword", back_populates="paper", cascade="all, delete-orphan")
    references = relationship("PaperReference", back_populates="paper", foreign_keys="[PaperReference.paper_id]", cascade="all, delete-orphan")
    analysis = relationship("PaperAnalysis", back_populates="paper", uselist=False, cascade="all, delete-orphan")
    chunks = relationship("PaperChunk", back_populates="paper", cascade="all, delete-orphan")
    projects = relationship("ProjectPaper", back_populates="paper", cascade="all, delete-orphan")
    saved_by = relationship("SavedPaper", back_populates="paper", cascade="all, delete-orphan")

class ProjectPaper(Base):
    __tablename__ = "project_papers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String(36), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    relevance_score = Column(Float, default=0.5)
    relevance_rationale = Column(Text, nullable=True)
    is_foundational = Column(Boolean, default=False)
    is_bookmarked = Column(Boolean, default=False)
    user_notes = Column(Text, nullable=True)
    status = Column(String(50), default="collected")  # collected, queued, analyzed, excluded
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    project = relationship("ResearchProject", back_populates="papers")
    paper = relationship("Paper", back_populates="projects")

class PaperAuthor(Base):
    __tablename__ = "paper_authors"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    affiliation = Column(String(500), nullable=True)
    orcid = Column(String(100), nullable=True)
    author_order = Column(Integer, default=0)

    paper = relationship("Paper", back_populates="authors")

class PaperKeyword(Base):
    __tablename__ = "paper_keywords"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    keyword = Column(String(255), nullable=False, index=True)
    score = Column(Float, default=1.0)

    paper = relationship("Paper", back_populates="keywords")

class PaperReference(Base):
    __tablename__ = "paper_references"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    referenced_paper_id = Column(String(36), ForeignKey("papers.id", ondelete="SET NULL"), nullable=True)
    raw_reference = Column(Text, nullable=False)
    ref_doi = Column(String(255), nullable=True)
    ref_title = Column(String(500), nullable=True)

    paper = relationship("Paper", foreign_keys=[paper_id], back_populates="references")

class PaperAnalysis(Base):
    __tablename__ = "paper_analyses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, unique=True)
    analysis_scope = Column(String(50), default="abstract_only")  # abstract_only, full_text
    
    # 17 Structured Dimensions required by Agent 5:
    research_problem = Column(Text, nullable=True)
    research_objectives = Column(Text, nullable=True)
    research_motivation = Column(Text, nullable=True)
    research_hypothesis = Column(Text, nullable=True)
    research_methodology = Column(Text, nullable=True)
    proposed_model = Column(Text, nullable=True)
    dataset = Column(Text, nullable=True)
    sample_size = Column(String(255), nullable=True)
    experimental_setup = Column(Text, nullable=True)
    evaluation_metrics = Column(JSON, default=list)  # list of metric names/descriptions
    major_findings = Column(JSON, default=list)     # list of findings
    performance_results = Column(JSON, default=dict) # metric: value map
    limitations = Column(JSON, default=list)        # list of limitations with citations
    future_work = Column(JSON, default=list)        # list of proposed future directions
    claimed_contributions = Column(JSON, default=list)
    research_assumptions = Column(JSON, default=list)
    reproducibility_info = Column(Text, nullable=True)
    
    evidence_citations = Column(JSON, default=dict) # claim -> section/page reference
    confidence_score = Column(Float, default=0.85)
    analyzed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    paper = relationship("Paper", back_populates="analysis")

class PaperChunk(Base):
    __tablename__ = "paper_chunks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    section_name = Column(String(255), default="Body")  # Introduction, Methodology, Results, etc.
    content = Column(Text, nullable=False)
    page_number = Column(Integer, nullable=True)
    token_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    paper = relationship("Paper", back_populates="chunks")
    embeddings = relationship("PaperEmbedding", back_populates="chunk", cascade="all, delete-orphan")

class PaperEmbedding(Base):
    __tablename__ = "paper_embeddings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    chunk_id = Column(String(36), ForeignKey("paper_chunks.id", ondelete="CASCADE"), nullable=False, index=True)
    model_name = Column(String(100), default="text-embedding-3-small")
    embedding_data = Column(JSON, nullable=False)  # Stored as JSON list of floats for portability, works with SQLite or pgvector
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    chunk = relationship("PaperChunk", back_populates="embeddings")

class SavedPaper(Base):
    __tablename__ = "saved_papers"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    paper_id = Column(String(36), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False, index=True)
    collection_id = Column(String(36), ForeignKey("paper_collections.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)
    saved_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="saved_papers")
    paper = relationship("Paper", back_populates="saved_by")
    collection = relationship("PaperCollection", back_populates="papers")

class PaperCollection(Base):
    __tablename__ = "paper_collections"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="collections")
    papers = relationship("SavedPaper", back_populates="collection")

